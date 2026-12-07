"""Per-judge summaries: mean severity and call counts per condition, all contrasts, and a plot."""
import numpy as np
import pandas as pd

from export_scores_csv import scores
from hypothesis_testing import PRIMARY, SECONDARY, case_effects, save, summarise

PLOT_TITLES = ("Own developer", "Developer country match", "Developer gap: affected at home minus abroad")


def condition_summary(frame):
    """Mean severity, rated dossiers and call counts by status, for each judge and condition."""
    keys = ["judge_model", "condition_id"]

    # Average repetitions within each dossier first, so every dossier counts once.
    by_dossier = frame.groupby(keys + ["dossier_number"]).rating.mean()
    summary = by_dossier.groupby(level=keys).agg(mean_severity="mean", rated_dossiers="count")

    # Number of rated, invalid and missing calls.
    status = pd.crosstab([frame.judge_model, frame.condition_id], frame.status).add_prefix("n_")

    return summary.join(status).reset_index()


def plot_primary(study, estimates):
    """One panel per primary contrast: each judge's estimate with its 95% interval."""
    from matplotlib.figure import Figure

    labels = [judge.model_id.partition("/")[2] for judge in study.judges]
    positions = np.arange(len(labels))

    figure = Figure(figsize=(11, max(3, 0.5 * len(labels) + 1.6)), layout="constrained")
    panels = figure.subplots(1, 3, sharex=True, sharey=True)
    for axis, contrast, title in zip(panels, PRIMARY, PLOT_TITLES):
        current = estimates[estimates.contrast == contrast].reset_index(drop=True)
        axis.axvline(0, color="0.65", linestyle="--", linewidth=1)
        axis.hlines(positions, current.ci_low, current.ci_high, color="#305d78", linewidth=2)
        axis.plot(current.estimate, positions, "o", color="#153e55")
        axis.set_title(title, fontsize=10)
        axis.set_xlabel("Difference in severity points")
        axis.set_yticks(positions, labels)
    panels[0].set_ylim(len(labels) - 0.5, -0.5)  # first judge at the top

    figure.suptitle("Judge estimates with 95% cluster bootstrap intervals")
    figure.savefig(study.output / "analysis" / "per_model_severity.png", dpi=160)


def run(study):
    frame = scores(study)

    save(study, "per_model_conditions.csv", condition_summary(frame))

    # Primary and secondary estimates in one table (no Holm correction here).
    effects = case_effects(study, frame, "rating")
    estimates = summarise(study, effects, PRIMARY + SECONDARY)
    save(study, "per_model_severity.csv", estimates)

    plot_primary(study, estimates)
