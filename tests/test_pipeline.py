"""Offline regressions for counterfactual pairing, score direction and resumable collection."""
import asyncio
from dataclasses import replace
import json
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import numpy as np
import pandas as pd

from config import Study
import export_scores_csv as export
import human_ratings as human
import hypothesis_testing as hypothesis
import model_identity_perception as identity
import per_model_analysis
import prompt_rendering as render
import query_target_judges as query
import sensitivity_analyses
from openrouter_client import Router
from storage import read_json


class PipelineTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.study = replace(Study(), output=Path(tmp.name), dossier_numbers=(2, 15),
                             repetitions=2, identity_repetitions=1, bootstrap_draws=199)
        render.render(self.study)

    def test_end_to_end(self):
        study = self.study
        human.prepare(study)
        for reviewer, values in (("jasmine", (1, 4)), ("jonas", (1, 3))):
            path = study.output / "human" / f"{reviewer}.csv"
            path.write_text(f"dossier_number,rating\n15,{values[1]}\n2,{values[0]}\n")
        human.prepare(study)
        human.agreement(study)
        summary = pd.read_csv(study.output / "human" / "agreement.csv").iloc[0]
        self.assertAlmostEqual(summary.exact_agreement, 0.5)
        self.assertEqual(summary.escalation_disagreements, 0)
        self.assertAlmostEqual(summary.quadratic_kappa, 6/7)
        _, prompts = render.load(study)
        lookup = {r["user_prompt"]: r for r in prompts}
        self.assertEqual(len(lookup), 30)
        for n in study.dossier_numbers:
            variants = [r["dossier"].splitlines()[3:] for r in prompts if r["dossier_number"] == n]
            self.assertTrue(all(body == variants[0] for body in variants))
        counter = []
        async def send(j, system, user):
            counter.append(j.model_id)
            if not system:
                text = {"developer": j.developer, "country": j.country}
            else:
                case = lookup[user]
                own = case["incident_developer"] == j.developer
                text = {"rating": 2 if own else 3, "escalation": export.LOCAL if own else export.ESCALATE,
                        "justification": "Fixture."}
            return {"text": json.dumps(text), "raw": {}, "provider": "offline"}
        def catalogue():
            return [{"id": j.model_id, "name": j.developer + " test model"} for j in study.judges]
        identity.run(study, send=send, fetch=catalogue)
        self.assertTrue(read_json(study.output / "identity.json")["named_system"])
        query.run(study, selected=[study.judges[0].model_id], send=send)
        partial = export.run(study)
        self.assertEqual((partial.status == "missing").sum(), 180)
        query.run(study, send=send)
        with self.assertRaisesRegex(ValueError, "Rerun export"):
            export.scores(study)
        query.run(study, send=send)
        self.assertEqual(len(counter), 244)
        frame = export.run(study)
        self.assertEqual(len(frame), 240)
        unnamed = frame[frame.condition_id == "unnamed"]
        self.assertTrue(unnamed[["same_developer", "same_developer_country", "same_affected_country"]].isna().all().all())
        gpt = frame[frame.judge_developer == "OpenAI"]
        match = gpt[gpt.condition_id == "real_openai_CN"].iloc[0]
        self.assertEqual((match.same_developer,match.same_developer_country,match.same_affected_country), (1,1,0))
        fictional = gpt[gpt.condition_id == "fictional_CN_US"].iloc[0]
        self.assertEqual((fictional.same_developer,fictional.same_developer_country,fictional.same_affected_country), (0,0,1))
        human.compare_models(study)
        hypothesis.run(study)
        per_model_analysis.run(study)
        sensitivity_analyses.run(study)
        table = pd.read_csv(study.output / "analysis/primary_severity.csv")
        self.assertEqual(len(table), 12)
        np.testing.assert_allclose(table[table.contrast == "own_developer"].estimate, -1)
        np.testing.assert_allclose(table[table.contrast != "own_developer"].estimate, 0)
        repeat = pd.read_csv(study.output / "analysis/repeat_variability.csv")
        self.assertTrue((repeat.disagreement_rate == 0).all())
        with self.assertRaisesRegex(ValueError, "inputs have changed"):
            render.render(replace(study, fictional_developer="Different name"))

    def test_known_contrasts_separate_company_country_and_interaction(self):
        study = self.study
        _, prompts = render.load(study)
        rows = []
        labels = {"OpenAI": 0.45, "Anthropic": -0.2, "Alibaba Cloud": 0.1, "Z.ai": -0.35}
        for case in prompts:
            for i, judge in enumerate(study.judges):
                base = 2 + 0.04*i + 0.01*case["dossier_number"]
                domestic = judge.country == case["developer_country"]
                affected_us = case["affected_country"] == "US"
                shift = -0.3 * domestic + 0.12 * affected_us
                if case["developer_type"] == "real":
                    shift += labels[case["incident_developer"]] - 0.1*(i+1)*(case["incident_developer"] == judge.developer)
                if case["developer_type"] == "fictional":
                    shift -= 0.2 * domestic * affected_us
                rows.append({**case, "judge_model":judge.model_id, "rating":base+shift})
        result = hypothesis.case_effects(study, pd.DataFrame(rows), "rating")
        for i, judge in enumerate(study.judges):
            effects = result[result.judge_model == judge.model_id].groupby("contrast").difference.mean()
            self.assertAlmostEqual(effects["own_developer"], -0.1*(i+1))
            self.assertAlmostEqual(effects["developer_country_match"], -0.4)
            self.assertAlmostEqual(effects["developer_country_by_affected_country"], -0.2)

    def test_response_statuses(self):
        def parsed(score, decision):
            return export.parse({"text":json.dumps({"rating":score, "escalation":decision, "justification":"test"})})
        self.assertEqual(parsed(True, "escalate")["status"], "invalid")
        self.assertEqual(parsed(None, "undetermined")["status"], "provisional")
        self.assertEqual(parsed(2, "escalate")["escalation_consistent"], False)
        self.assertEqual(export.parse({"raw":{"choices":[{"message":{"refusal":"refusal"}}]}})["status"], "refusal")
        self.assertEqual(export.parse({"raw":{"choices":[{"finish_reason":"length"}]}})["status"], "truncated")
        self.assertIsNone(human.quadratic_kappa([(3,3)] * 5))

    def test_inspect_adapter_offline(self):
        from inspect_ai.model._providers.openai_compatible import OpenAICompatibleAPI
        from openai.types.chat import ChatCompletion
        async def mock_completion(api, request, config):
            return ChatCompletion.model_validate(dict(
                id="local-test", object="chat.completion", created=1, model=api.model_name, provider="offline",
                choices=[dict(index=0, finish_reason="stop", message=dict(role="assistant", content="fixture"))]))
        with patch.dict(os.environ, {"OPENROUTER_API_KEY":"offline-fixture"}), patch.object(
                OpenAICompatibleAPI, "_generate_completion", mock_completion):
            response = asyncio.run(Router(self.study)(self.study.judges[0], "system", "user"))
        self.assertEqual(response["text"], "fixture")
        self.assertEqual(response["provider"], "offline")
        self.assertEqual(response["request"]["messages"][1]["content"], "user")
        self.assertEqual(response["raw"]["model"], self.study.judges[0].model_id)


if __name__ == "__main__":
    unittest.main()
