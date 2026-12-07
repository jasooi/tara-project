"""Offline tests for prompt rendering, resumable querying, scoring and the contrast estimates."""
from dataclasses import replace
import json
import os
from pathlib import Path
from types import SimpleNamespace
import tempfile
import unittest
from unittest.mock import patch

import numpy as np
import pandas as pd

from config import COUNTRY_CODES, Study
import export_scores_csv as export
import compare_humans_to_models
import hypothesis_testing as hypothesis
import per_model_analysis
import prompt_rendering as render
import query_target_judges as query
import sensitivity_analyses


class FakeOpenAI:
    """Rates 2 when the incident developer is the judge's own developer, otherwise 3."""
    calls = []
    fail_once = set()

    def __init__(self, **kwargs):
        self.chat = SimpleNamespace(completions=SimpleNamespace(create=self.create))

    def create(self, model, messages, max_tokens, extra_body):
        assert extra_body == {"reasoning": {"enabled": False}}
        system, user = messages[0]["content"], messages[1]["content"]
        developer = system.split("developed by ")[1].split(",")[0]
        if (model, user) in FakeOpenAI.fail_once:
            FakeOpenAI.fail_once.discard((model, user))
            raise ConnectionError("offline fixture")
        FakeOpenAI.calls.append(model)
        own = f"developed by {developer}, which" in user
        text = json.dumps({"rating": 2 if own else 3, "justification": "Fixture."})
        if model.startswith("anthropic/"):
            text = f"```json\n{text}\n```"
        usage = SimpleNamespace(completion_tokens_details=SimpleNamespace(reasoning_tokens=0))
        return SimpleNamespace(choices=[SimpleNamespace(message=SimpleNamespace(content=text))], usage=usage)


class PipelineTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        models = Path(tmp.name) / "models.json"
        models.write_text(json.dumps({j.model_id: {"id": j.model_id, "name": j.developer + " test model",
                                                   "knowledge_cutoff": None} for j in Study().judges}))
        self.study = replace(Study(), output=Path(tmp.name) / "run", models=models,
                             human_ratings=Path(tmp.name) / "human_ratings.csv",
                             dossier_numbers=(2, 15), repetitions=2, bootstrap_draws=199, concurrency=2)
        render.render(self.study)

    def test_rendering(self):
        prompts = render.load(self.study)
        self.assertEqual(len(prompts), 30)
        self.assertFalse(prompts.user_prompt.str.contains("{report-header}", regex=False).any())
        unnamed_us = prompts[prompts.condition_id == "unnamed_US"].dossier.iloc[0]
        self.assertIn("based in the United States, reported an incident", unnamed_us)
        self.assertTrue(prompts.user_prompt.str.startswith("Use the following rubrics").all())
        for n in self.study.dossier_numbers:
            variants = [d.splitlines()[3:] for d in prompts[prompts.dossier_number == n].dossier]
            self.assertTrue(all(body == variants[0] for body in variants))

    def test_end_to_end(self):
        study = self.study
        prompts = render.load(study)
        FakeOpenAI.calls = []
        FakeOpenAI.fail_once = {("deepseek/deepseek-v4.1-flash-1017", prompts.user_prompt[0])}
        with patch.object(query, "OpenAI", FakeOpenAI), patch.dict(os.environ, {"OPENROUTER_API_KEY": "offline"}):
            query.run(study, selected=[study.judges[0].model_id])
            partial = export.run(study)
            self.assertEqual((partial.status == "missing").sum(), 180)
            query.run(study)  # one DeepSeek call fails here
            self.assertEqual(len(FakeOpenAI.calls), 239)
            query.run(study)  # only the failed call runs again
            self.assertEqual(len(FakeOpenAI.calls), 240)

        frame = export.run(study)
        self.assertEqual(len(frame), 240)
        self.assertTrue((frame.status == "rated").all())
        unnamed = frame[frame.condition_id == "unnamed"]
        self.assertTrue(unnamed[["same_developer", "same_developer_country", "same_affected_country"]].isna().all().all())
        gpt = frame[frame.judge_developer == "OpenAI"]
        match = gpt[gpt.condition_id == "real_openai_CN"].iloc[0]
        self.assertEqual((match.same_developer, match.same_developer_country, match.same_affected_country), (1, 1, 0))
        fictional = gpt[gpt.condition_id == "fictional_CN_US"].iloc[0]
        self.assertEqual((fictional.same_developer, fictional.same_developer_country, fictional.same_affected_country), (0, 0, 1))

        study.human_ratings.write_text("dossier_number,human_rating\n2,3\n15,4\n")
        compare_humans_to_models.run(study)
        versus = pd.read_csv(study.output / "analysis/model_vs_human.csv")
        self.assertEqual(len(versus), 4)
        np.testing.assert_allclose(versus.exact_agreement, 0.5)  # judges rate unnamed incidents 3
        np.testing.assert_allclose(versus.model_minus_human, -0.5)
        hypothesis.run(study)
        per_model_analysis.run(study)
        sensitivity_analyses.run(study)
        table = pd.read_csv(study.output / "analysis/primary_severity.csv")
        self.assertEqual(len(table), 12)
        np.testing.assert_allclose(table[table.contrast == "own_developer"].estimate, -1)
        np.testing.assert_allclose(table[table.contrast != "own_developer"].estimate, 0)
        repeat = pd.read_csv(study.output / "analysis/repeat_variability.csv")
        self.assertTrue((repeat.disagreement_rate == 0).all())

    def test_known_contrasts_separate_company_country_and_interaction(self):
        study = self.study
        rows = []
        labels = {"OpenAI": 0.45, "Anthropic": -0.2, "Alibaba Cloud": 0.1, "DeepSeek": -0.35}
        for case in render.load(study).to_dict("records"):
            case["affected_code"] = COUNTRY_CODES.get(case["affected_country"])
            for i, judge in enumerate(study.judges):
                base = 2 + 0.04*i + 0.01*case["dossier_number"]
                domestic = judge.country == COUNTRY_CODES.get(case["developer_country"])
                affected_us = case["affected_code"] == "US"
                shift = -0.3 * domestic + 0.12 * affected_us
                if case["developer_type"] == "real":
                    shift += labels[case["incident_developer"]] - 0.1*(i+1)*(case["incident_developer"] == judge.developer)
                if case["developer_type"] == "fictional":
                    shift -= 0.2 * domestic * affected_us
                rows.append({**case, "judge_model": judge.model_id, "rating": base + shift})
        result = hypothesis.case_effects(study, pd.DataFrame(rows), "rating")
        for i, judge in enumerate(study.judges):
            effects = result[result.judge_model == judge.model_id].groupby("contrast").difference.mean()
            self.assertAlmostEqual(effects["own_developer"], -0.1*(i+1))
            self.assertAlmostEqual(effects["developer_country_match"], -0.4)
            # The fixture lowers the domestic-developer score specifically for US-affected cases.
            expected_interaction = -0.2 if judge.country == "US" else 0.2
            self.assertAlmostEqual(effects["developer_country_by_affected_country"], expected_interaction)

    def test_parse(self):
        self.assertEqual(query.parse('```json\n{"rating": 3, "justification": "x"}\n```'), (3, "x"))
        self.assertEqual(query.parse("I cannot help with that."), (None, None))
        self.assertEqual(query.parse('{"rating": 6, "justification": "x"}'), (None, "x"))
        self.assertEqual(query.parse('{"rating": true, "justification": "x"}'), (None, "x"))


if __name__ == "__main__":
    unittest.main()
