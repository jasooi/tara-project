"""Edit STAGES below, then run python main.py from the repository."""
from dataclasses import replace
from pathlib import Path
import sys

import human_ratings
import model_identity_perception
import prompt_rendering
import query_target_judges
import export_scores_csv
from config import ROOT, Study
from storage import run_lock

# Switch individual stages on or off. Enabled stages run from top to bottom.
STAGES = {
    "prompt_rendering": True,
    "prepare_human_ratings": True,
    "human_agreement": False,
    "model_identity_perception": False,
    "query_target_judges": False,
    "export_scores_csv": False,
    "compare_humans_to_models": False,
    "hypothesis_testing": False,
    "per_model_analysis": False,
    "sensitivity_analyses": False,
}

RUN_NAME = "tara-v1"
REPETITIONS = 5
FICTIONAL_DEVELOPER = "Velarin Systems"  # study working name; used in both countries
DOSSIER_NUMBERS = tuple(range(1, 51))
SELECTED_JUDGES = ()  # query just these OpenRouter IDs, or () for every registered judge


def run(study, stages, selected_judges=()):
    study.validate()
    with run_lock(study.output):
        for name, enabled in stages.items():
            if not enabled:
                continue
            print(f"\n[{name}]", flush=True)
            if name == "prompt_rendering":
                prompt_rendering.render(study)
            elif name == "prepare_human_ratings":
                human_ratings.prepare(study)
            elif name == "human_agreement":
                human_ratings.agreement(study)
            elif name == "model_identity_perception":
                model_identity_perception.run(study)
            elif name == "query_target_judges":
                query_target_judges.run(study, selected=selected_judges)
            elif name == "export_scores_csv":
                export_scores_csv.run(study)
            elif name == "compare_humans_to_models":
                human_ratings.compare_models(study)
            elif name in ("hypothesis_testing", "per_model_analysis", "sensitivity_analyses"):
                # Numerical libraries are needed only for the analysis stages.
                from importlib import import_module
                import_module(name).run(study)
            else:
                raise ValueError(f"Unknown pipeline stage: {name}.")
    print(f"Run directory: {study.output}")


if __name__ == "__main__":
    if Path(RUN_NAME).name != RUN_NAME or RUN_NAME in ("", ".", ".."):
        sys.exit("RUN_NAME must be a single directory name.")
    study = replace(Study(), output=ROOT / "outputs" / RUN_NAME, repetitions=REPETITIONS,
                    fictional_developer=FICTIONAL_DEVELOPER, dossier_numbers=DOSSIER_NUMBERS)
    try:
        run(study, STAGES, SELECTED_JUDGES)
    except (ValueError, FileNotFoundError, ModuleNotFoundError) as exc:
        sys.exit(str(exc))
