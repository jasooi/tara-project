"""Combine every judge's result CSV with the prompt details into one table: one row per planned call.

The analysis stages call scores() directly; the export stage also saves the table as scores.csv.
"""
import pandas as pd

from config import COUNTRY_CODES
from prompt_rendering import load

RESULT_COLUMNS = ["prompt_id", "judge_model", "repetition", "rating", "justification", "response",
                  "reasoning_tokens"]


def match(values, references):
    """1 where a value equals its reference, 0 where it does not, NA where the value is unspecified."""
    flags = [None if pd.isna(value) else int(value == reference)
             for value, reference in zip(values, references)]
    return pd.Series(flags, index=values.index, dtype="Int8")


def scores(study):
    """One row per planned call (prompt x judge x repetition), with its rating, status and match flags."""
    # 1. Every planned call: each prompt, for each judge and repetition.
    prompts = load(study).drop(columns=["dossier", "user_prompt"])
    planned = pd.concat([prompts.assign(judge_model=judge.model_id, judge_developer=judge.developer,
                                        judge_country=judge.country, repetition=repetition)
                         for judge in study.judges
                         for repetition in range(1, study.repetitions + 1)])

    # 2. Attach the saved answers from every CSV in the analysis results folder.
    if not study.analysis_results.is_dir():
        raise FileNotFoundError(f"No results folder at {study.analysis_results}. "
                                "Check ANALYSIS_RESULTS_FOLDER in main.py.")
    files = sorted(study.analysis_results.glob("*.csv"))
    if files:
        results = pd.concat(pd.read_csv(path) for path in files)
    else:
        results = pd.DataFrame(columns=RESULT_COLUMNS)
    frame = planned.merge(results, on=["prompt_id", "judge_model", "repetition"], how="left", indicator=True)

    # 3. Status: rated (valid 1-5 rating), invalid (answered, no valid rating) or missing (not run yet).
    frame["rating"] = frame.rating.astype("Int8")
    frame["status"] = "rated"
    frame.loc[frame.rating.isna(), "status"] = "invalid"
    frame.loc[frame._merge == "left_only", "status"] = "missing"
    frame = frame.drop(columns="_merge")

    # 4. Country codes (US/CN, or NA when the condition leaves the country unspecified).
    frame["affected_code"] = frame.affected_country.map(COUNTRY_CODES)
    frame["developer_code"] = frame.developer_country.map(COUNTRY_CODES)

    # 5. Does the condition match the judge? (NA when the condition leaves it unspecified.)
    named_developer = frame.incident_developer.where(frame.developer_type != "unnamed")
    frame["same_developer"] = match(named_developer, frame.judge_developer)
    frame["same_developer_country"] = match(frame.developer_code, frame.judge_country)
    frame["same_affected_country"] = match(frame.affected_code, frame.judge_country)

    return frame


def run(study):
    frame = scores(study)
    frame.to_csv(study.output / "scores.csv", index=False)
    print(f"Read results from {study.analysis_results}.")
    print(f"Wrote {len(frame)} planned calls to scores.csv: {frame.status.value_counts().to_dict()}")
    return frame
