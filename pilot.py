"""Small pilot to run before the full study. It makes real OpenRouter calls.

Runs the same rendering and querying code as main.py, but on one dossier, every condition and
one repetition: 15 calls per judge, 60 in total (well under $1). Results go to outputs/pilot/,
so the real run folder is untouched.

    python pilot.py

Then it prints, for each judge, whether:
  - every call succeeded (failed calls are retried if you run the pilot again),
  - every answer had a valid 1-5 rating,
  - reasoning was really off (reasoning_tokens should be 0 or empty).

The pilot is resumable like the real run: answers already saved are skipped. To start the pilot
from scratch, delete outputs/pilot/. Check the cost of the calls on OpenRouter's Activity page.
"""
from dataclasses import replace

import prompt_rendering
import query_target_judges
from config import JUDGES, ROOT, Study
from export_scores_csv import scores

# ---- Pilot settings ------------------------------------------------------------------------

DOSSIER_NUMBERS = (1,)  # which dossiers to use
REPETITIONS = 1
MODELS_TO_RUN = ("anthropic/claude-sonnet-5",)      # model IDs to pilot, e.g. ("anthropic/claude-sonnet-5",); empty = all judges


def report(study):
    """Print one block of checks per judge."""
    frame = scores(study)

    for judge in study.judges:
        calls = frame[frame.judge_model == judge.model_id]
        answered = calls[calls.status != "missing"]
        status = calls.status.value_counts()
        reasoned = (answered.reasoning_tokens > 0).sum()
        unreported = answered.reasoning_tokens.isna().sum()

        print("=======================")
        print(judge.model_id)
        print(f"  calls:     {len(calls)} planned, {len(answered)} answered, "
              f"{status.get('missing', 0)} failed")
        print(f"  ratings:   {status.get('rated', 0)} valid, {status.get('invalid', 0)} invalid")
        print(f"  reasoning: {reasoned} answers used reasoning tokens "
              f"(max {answered.reasoning_tokens.max():.0f}), {unreported} did not report them")

        # One valid answer, to eyeball the rating and justification.
        rated = answered[answered.status == "rated"]
        if len(rated):
            example = rated.iloc[0]
            print(f"  example:   {example.prompt_id} rated {example.rating}: {example.justification}")

        # Problems worth looking at before the full run.
        if status.get("missing", 0):
            print("  CHECK: some calls failed. See the errors printed above, then run the pilot again.")
        if status.get("invalid", 0):
            response = answered[answered.status == "invalid"].response.iloc[0]
            print(f"  CHECK: some answers had no valid rating. Example response:\n    {response!r}")
        if reasoned:
            print("  CHECK: this model reasoned although reasoning was turned off.")


def main():
    judges = tuple(judge for judge in JUDGES if not MODELS_TO_RUN or judge.model_id in MODELS_TO_RUN)
    study = replace(Study(), output=ROOT / "outputs" / "pilot", judges=judges,
                    repetitions=REPETITIONS, dossier_numbers=DOSSIER_NUMBERS)

    prompt_rendering.render(study)
    query_target_judges.run(study)
    report(study)


if __name__ == "__main__":
    main()
