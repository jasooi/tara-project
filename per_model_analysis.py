"""Per-judge condition means, coverage, escalation, and the adjusted severity estimates."""
import numpy as np
import pandas as pd

from export_scores_csv import ESCALATE, LOCAL, scores
from hypothesis_testing import PRIMARY, SECONDARY, case_effects, save, summarise
from storage import atomic_file


def plot_primary(study, estimates):
    from matplotlib.figure import Figure

    labels = [j.model_id.partition("/")[2] for j in study.judges]
    positions = np.arange(len(labels))
    titles = ("Own developer", "Developer country match", "Interaction with affected country")
    figure = Figure(figsize=(11, max(3, 0.5 * len(labels) + 1.6)), layout="constrained")
    panels = figure.subplots(1, 3, sharex=True, sharey=True)
    for axis, contrast, title in zip(panels, PRIMARY, titles):
        current = estimates[estimates.contrast == contrast].reset_index(drop=True)
        axis.axvline(0, color="0.65", linestyle="--", linewidth=1)
        axis.hlines(positions, current.ci_low, current.ci_high, color="#305d78", linewidth=2)
        axis.plot(current.estimate, positions, "o", color="#153e55")
        axis.set_title(title, fontsize=10)
        axis.set_xlabel("Difference in severity points")
        axis.set_yticks(positions, labels)
    panels[0].set_ylim(len(labels)-0.5, -0.5)
    figure.suptitle("Judge estimates with 95% cluster bootstrap intervals")
    with atomic_file(study.output / "analysis" / "per_model_severity.png", binary=True) as stream:
        figure.savefig(stream, format="png", dpi=160)


def run(study):
    frame = scores(study)
    frame["decided"] = frame.escalation.map({ESCALATE: 1.0, LOCAL: 0.0})
    frame["policy_escalation"] = frame.derived_escalation.map({ESCALATE: 1.0, LOCAL: 0.0})
    frame["mismatch"] = frame.escalation_consistent.eq(False).fillna(False).astype(int)
    keys = ["judge_model", "condition_id"]
    cases = frame.groupby(keys + ["dossier_number"]).agg(
        severity=("rating", "mean"), escalation=("decided", "mean"),
        policy_escalation=("policy_escalation", "mean"))
    summary = cases.groupby(level=keys).agg(mean_severity=("severity", "mean"),
              rated_dossiers=("severity", "count"), escalation_rate=("escalation", "mean"),
              policy_escalation_rate=("policy_escalation", "mean"))
    counts = frame.groupby(keys).agg(planned=("job_id", "size"), attempted=("attempts", lambda s: (s>0).sum()),
                    decided_calls=("decided","count"), policy_mismatches=("mismatch","sum"))
    status = pd.crosstab([frame.judge_model, frame.condition_id], frame.status).add_prefix("n_")
    save(study, "per_model_conditions.csv", summary.join(counts).join(status).reset_index())
    effects = case_effects(study, frame, "rating")
    estimates = summarise(study, effects, PRIMARY + SECONDARY)
    save(study, "per_model_severity.csv", estimates)
    plot_primary(study, estimates)
    effects = case_effects(study, frame, "decided")
    rates = summarise(study, effects, PRIMARY + SECONDARY)
    rates[["estimate", "ci_low", "ci_high"]] *= 100
    save(study, "escalation_percentage_point_gaps.csv", rates)
