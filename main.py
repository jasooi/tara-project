"""Run the study. Edit the settings below, then run python main.py.

Before the first run: run python model_identity_perception.py and check models.json,
and check the 15 conditions in conditions.json.
"""
from dataclasses import replace

import compare_humans_to_models
import export_scores_csv
import hypothesis_testing
import per_model_analysis
import prompt_rendering
import query_target_judges
import sensitivity_analyses
from config import ROOT, Study

# Switch individual stages on or off. Enabled stages run from top to bottom.
# Leave prompt_rendering off to reuse the prompts.csv already in the run folder.
STAGES = {
    "prompt_rendering": True,
    "query_target_judges": True,
    "export_scores_csv": False,
    "compare_humans_to_models": False,
    "hypothesis_testing": False,
    "per_model_analysis": False,
    "sensitivity_analyses": False,
}

RUN_NAME = "tara-v1"                   # outputs go to outputs/<RUN_NAME>/
REPETITIONS = 5                        # times each prompt is sent to each judge
DOSSIER_NUMBERS = tuple(range(1, 51))  # dossiers to render
# Judges that query_target_judges runs on this machine, or () for all four:
# "openai/gpt-6-luna", "anthropic/claude-sonnet-5", "qwen/qwen3.6-35b-a3b", "deepseek/deepseek-v4.1-flash-1017"
MODELS_TO_RUN = ("openai/gpt-6-luna", "qwen/qwen3.6-35b-a3b", "deepseek/deepseek-v4.1-flash-1017")


def run(study, stages, models_to_run=()):
    """Run the enabled stages in order."""
    for name, enabled in stages.items():
        if not enabled:
            continue
        print(f"\n[{name}]", flush=True)

        if name == "prompt_rendering":
            prompt_rendering.render(study)
        elif name == "query_target_judges":
            query_target_judges.run(study, selected=models_to_run)
        elif name == "export_scores_csv":
            export_scores_csv.run(study)
        elif name == "compare_humans_to_models":
            compare_humans_to_models.run(study)
        elif name == "hypothesis_testing":
            hypothesis_testing.run(study)
        elif name == "per_model_analysis":
            per_model_analysis.run(study)
        elif name == "sensitivity_analyses":
            sensitivity_analyses.run(study)

    print(f"Run directory: {study.output}")


if __name__ == "__main__":
    study = replace(Study(), output=ROOT / "outputs" / RUN_NAME, repetitions=REPETITIONS,
                    dossier_numbers=DOSSIER_NUMBERS)
    run(study, STAGES, MODELS_TO_RUN)
