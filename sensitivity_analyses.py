"""Ordinal thresholds, repeat variability, missing outcomes, and source-date sensitivity."""
import numpy as np
import pandas as pd

from export_scores_csv import scores
from hypothesis_testing import case_effects, save, summarise
from storage import read_json


def run(study):
    frame = scores(study)
    tables = []
    # All ordinal cut points: estimates are differences in probability, in percentage points.
    for threshold in (2, 3, 4):
        frame["outcome"] = frame.rating.ge(threshold).astype("Float64")
        table = summarise(study, case_effects(study, frame, "outcome"))
        table.insert(0, "rating_at_least", threshold)
        table[["estimate", "ci_low", "ci_high"]] *= 100
        tables.append(table)
    save(study, "ordinal_thresholds_pp.csv", pd.concat(tables, ignore_index=True))
    # Frequency of disagreements across all unordered pairs of rated repetitions.
    rows = []
    for (model, prompt), group in frame.groupby(["judge_model", "prompt_id"]):
        rated = group.rating.dropna()
        n = len(rated)
        equal = sum(k*(k-1)//2 for k in rated.value_counts() if k)
        pairs = n*(n-1)//2
        rows.append(dict(judge_model=model, prompt_id=prompt, planned=len(group), rated=n,
                         provisional=(group.status == "provisional").sum(), rated_pairs=pairs,
                         disagreeing_pairs=pairs-equal, disagreement_rate=(pairs-equal)/pairs if pairs else np.nan))
    save(study, "repeat_variability.csv", pd.DataFrame(rows))
    counts = frame.groupby(["judge_model", "condition_id", "status"]).size().rename("calls").reset_index()
    save(study, "status_by_condition.csv", counts)

    path = study.output / "model_catalogue.json"
    registry = read_json(path) if path.exists() else {}
    cutoffs = {j.model_id: j.knowledge_cutoff or registry.get(j.model_id, {}).get("knowledge_cutoff")
               for j in study.judges}
    dates = pd.to_datetime(frame.source_publication_date, errors="coerce")
    cutoff = pd.to_datetime(frame.judge_model.map(cutoffs), errors="coerce")
    eligible = frame[dates > cutoff].copy()
    table = summarise(study, case_effects(study, eligible, "rating"))
    table["judge_cutoff"] = table.judge_model.map(cutoffs)
    table["scope"] = "Public source first published after the judge cutoff; complete comparison cells required."
    save(study, "knowledge_cutoff.csv", table)
    if eligible.empty:
        print("Knowledge-cutoff estimates unavailable: no eligible dated public source/model pairs.")
