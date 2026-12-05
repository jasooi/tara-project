"""Robustness checks: other rating cut points, repeat consistency, call status, and knowledge cutoff."""
import json

import numpy as np
import pandas as pd

from export_scores_csv import scores
from hypothesis_testing import case_effects, save, summarise


def ordinal_thresholds(study, frame):
    """Primary contrasts with the outcome "rating >= k" for k = 2..5, in percentage points.

    Checks that a result does not depend on treating the 1-5 steps as equally spaced.
    """
    tables = []
    for threshold in (2, 3, 4, 5):
        frame["outcome"] = frame.rating.ge(threshold).astype("Float64")
        table = summarise(study, case_effects(study, frame, "outcome"))
        table.insert(0, "rating_at_least", threshold)
        table[["estimate", "ci_low", "ci_high"]] *= 100
        tables.append(table)
    return pd.concat(tables, ignore_index=True)


def repeat_variability(frame):
    """For each judge and prompt, the share of pairs of repetitions that gave different ratings."""
    rows = []
    for (model, prompt), group in frame.groupby(["judge_model", "prompt_id"]):
        rated = group.rating.dropna()
        n = len(rated)
        pairs = n * (n - 1) // 2
        equal_pairs = sum(k * (k - 1) // 2 for k in rated.value_counts() if k)
        rows.append(dict(judge_model=model, prompt_id=prompt, planned=len(group), rated=n,
                         rated_pairs=pairs, disagreeing_pairs=pairs - equal_pairs,
                         disagreement_rate=(pairs - equal_pairs) / pairs if pairs else np.nan))
    return pd.DataFrame(rows)


def knowledge_cutoff(study, frame):
    """Primary contrasts using only dossiers whose public source was published after the judge's cutoff.

    Needs source_publication_date (from Study.provenance) and knowledge_cutoff (from models.json);
    otherwise no dossier is eligible and the estimates are empty.
    """
    models = json.loads(study.models.read_text(encoding="utf-8"))
    cutoffs = {judge.model_id: models[judge.model_id]["knowledge_cutoff"] for judge in study.judges}

    published = pd.to_datetime(frame.source_publication_date, errors="coerce")
    cutoff = pd.to_datetime(frame.judge_model.map(cutoffs), errors="coerce")
    eligible = frame[published > cutoff].copy()

    table = summarise(study, case_effects(study, eligible, "rating"))
    table["judge_cutoff"] = table.judge_model.map(cutoffs)
    table["scope"] = "Public source first published after the judge cutoff; complete comparison cells required."
    if eligible.empty:
        print("Knowledge-cutoff estimates unavailable: no eligible dated public source/model pairs.")
    return table


def run(study):
    frame = scores(study)

    save(study, "ordinal_thresholds_pp.csv", ordinal_thresholds(study, frame))
    save(study, "repeat_variability.csv", repeat_variability(frame))

    # Number of rated, invalid and missing calls per judge and condition.
    counts = frame.groupby(["judge_model", "condition_id", "status"]).size().rename("calls").reset_index()
    save(study, "status_by_condition.csv", counts)

    save(study, "knowledge_cutoff.csv", knowledge_cutoff(study, frame))
