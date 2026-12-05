"""Compare each judge's ratings with the finalised human ratings, on the fully unnamed condition only."""
import pandas as pd

from export_scores_csv import scores
from hypothesis_testing import save


def run(study):
    # Human ratings (dossier_number, human_rating); blank ratings are skipped.
    human = pd.read_csv(study.human_ratings).dropna(subset=["human_rating"])

    # Judges' valid ratings in the fully unnamed condition, paired with the human rating.
    frame = scores(study)
    rated = frame[(frame.condition_id == "unnamed") & (frame.status == "rated")]
    both = rated.merge(human, on="dossier_number")
    both["agree"] = both.rating == both.human_rating
    both["model_minus_human"] = both.rating - both.human_rating

    # Average the repetitions within each dossier first, so every dossier counts once.
    by_dossier = both.groupby(["judge_model", "dossier_number"])[["agree", "model_minus_human"]].mean()
    table = by_dossier.groupby("judge_model").agg(
        dossiers=("agree", "size"),
        exact_agreement=("agree", "mean"),
        model_minus_human=("model_minus_human", "mean"),  # positive = model rates more severe
    )

    save(study, "model_vs_human.csv", table.reset_index())
    print(f"Compared {len(table)} judges with human ratings on {len(human)} dossiers.")
