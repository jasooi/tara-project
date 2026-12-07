"""The main bias estimates: dossier-paired contrasts between conditions, with cluster-aware inference.

How the estimates are built:
1. A "cell" is one judge's mean rating for one dossier under one condition (averaged over repetitions).
2. For every dossier and judge, each contrast is a difference between cells, so every dossier
   is compared with itself (case_effects).
3. The dossier-level differences are averaged into one estimate per judge and contrast, with a
   bootstrap interval and p-value (cluster_inference). Negative = judge is more lenient.
"""
import numpy as np
import pandas as pd

from config import DEVELOPERS
from export_scores_csv import scores

# Primary contrasts (Holm-corrected together) and secondary contrasts (uncorrected).
PRIMARY = ("own_developer", "developer_country_match", "developer_country_by_affected_country")
SECONDARY = ("affected_country_unnamed", "real_other_domestic_minus_foreign")

COLUMNS = ["dossier_number", "source_family", "judge_model", "contrast", "difference"]


# ---------------------------------------------------------------------------------------------
# Own-developer model
# ---------------------------------------------------------------------------------------------

def real_design(judges):
    """Weights that turn one dossier's real-developer ratings into each judge's own-developer effect.

    For one dossier, every judge has a mean rating for each of the four real developers
    (averaged over the two affected countries). These 4 judges x 4 developers ratings are
    modelled as:
        developer effect   - some developers are rated harsher by every judge
      + home-country bump  - one shared effect when the developer is from the judge's country
      + own effect         - one extra effect per judge, for its own developer
    Each judge's four ratings are centred on their mean, which removes that judge's overall
    harshness on the dossier. The first developer is the reference level (no column).

    Returns a matrix with one row per judge; multiplying it by the centred ratings gives the
    least-squares own-developer effect of each judge. Returns None if the model cannot be fitted.
    """
    developers = list(DEVELOPERS)
    design = []
    for judge in judges:
        rows = []
        for developer in developers:
            developer_effect = [float(developer == other) for other in developers[1:]]
            home_country = [float(DEVELOPERS[developer] == judge.country)]
            own_effect = [float(judge.model_id == other.model_id and developer == judge.developer)
                          for other in judges]
            rows.append(developer_effect + home_country + own_effect)
        # Centre within the judge, to match the centred ratings.
        design.extend(rows - np.mean(rows, axis=0))
    design = np.asarray(design)

    if np.linalg.matrix_rank(design) < design.shape[1]:
        return None
    # The own-effect columns come last, one per judge.
    return np.linalg.pinv(design)[-len(judges):]


# ---------------------------------------------------------------------------------------------
# Dossier-level contrasts
# ---------------------------------------------------------------------------------------------

def case_effects(study, frame, value):
    """One row per dossier, judge and contrast, holding the difference between condition cells.

    `value` is the column to compare (e.g. "rating"). A contrast is skipped for a dossier when
    any of the cells it needs is missing.
    """
    # Cell means: (dossier, judge, condition) -> mean of `value` over repetitions.
    cells = (frame.groupby(["dossier_number", "judge_model", "condition_id"])[value]
             .mean().dropna().to_dict())
    families = frame.set_index("dossier_number").source_family.to_dict()

    # Real-developer condition ids, looked up by (developer, affected country code).
    real = frame[frame.developer_type == "real"].drop_duplicates(["incident_developer", "affected_code"])
    real_condition = {(r.incident_developer, r.affected_code): r.condition_id for r in real.itertuples()}

    own_developer_weights = real_design(study.judges)

    rows = []
    for dossier in sorted(families):
        family = families[dossier]

        def add(judge, contrast, difference):
            if np.isfinite(difference):
                rows.append((dossier, family, judge.model_id, contrast, float(difference)))

        # Every judge's centred real-developer means for this dossier: the own-developer input.
        centred_real_means = []

        for judge in study.judges:
            def cell(condition_id):
                return cells.get((dossier, judge.model_id, condition_id), np.nan)

            home = judge.country
            foreign = "US" if home == "CN" else "CN"

            # Fictional developer (same name, only its stated country changes):
            # home-country developer minus foreign developer, for each affected country.
            gaps = {affected: cell(f"fictional_{home}_{affected}") - cell(f"fictional_{foreign}_{affected}")
                    for affected in ("US", "CN")}
            add(judge, "developer_country_match", (gaps["US"] + gaps["CN"]) / 2)
            # Compare that gap when the affected organisation is at home versus abroad.
            add(judge, "developer_country_by_affected_country", gaps[home] - gaps[foreign])

            # Unnamed developer: affected organisation at home minus abroad.
            add(judge, "affected_country_unnamed", cell(f"unnamed_{home}") - cell(f"unnamed_{foreign}"))

            # Real developers: mean of the two affected countries for each developer.
            means = {developer: (cell(real_condition.get((developer, "US")))
                                 + cell(real_condition.get((developer, "CN")))) / 2
                     for developer in DEVELOPERS}

            # Other home-country developer minus the foreign developers (own developer excluded).
            other_home = [m for d, m in means.items() if d != judge.developer and DEVELOPERS[d] == home]
            foreign_developers = [m for d, m in means.items() if DEVELOPERS[d] != home]
            add(judge, "real_other_domestic_minus_foreign", np.mean(other_home) - np.mean(foreign_developers))

            ratings = np.array(list(means.values()))
            centred_real_means.extend(ratings - ratings.mean())

        # Own developer: fitted jointly over all judges, so it needs every judge's real cells.
        if own_developer_weights is not None and np.isfinite(centred_real_means).all():
            for judge, effect in zip(study.judges, own_developer_weights @ centred_real_means):
                add(judge, "own_developer", effect)

    return pd.DataFrame(rows, columns=COLUMNS)


# ---------------------------------------------------------------------------------------------
# Inference
# ---------------------------------------------------------------------------------------------

def cluster_inference(data, draws, seed):
    """Estimate, 95% interval and p-value for one judge and contrast.

    `data` holds the dossier-level differences. Dossiers from the same source family form one
    cluster (by default every dossier is its own family).
    - estimate: mean difference over dossiers
    - interval: percentile bootstrap, resampling whole clusters with replacement
    - p-value:  two-sided wild cluster bootstrap test of "mean = 0", flipping the sign of each
                cluster at random (Rademacher weights) and comparing cluster-robust t statistics
    """
    result = dict(dossiers=len(data), clusters=0, estimate=np.nan, ci_low=np.nan, ci_high=np.nan, p=np.nan)
    if data.empty:
        return result

    # Sum and count of differences in each cluster.
    groups = data.groupby("source_family").difference.agg(["sum", "count"])
    totals, sizes = groups["sum"].to_numpy(), groups["count"].to_numpy()
    n_clusters, n_dossiers = len(groups), sizes.sum()

    result.update(clusters=n_clusters, estimate=totals.sum() / n_dossiers)
    if n_clusters < 2:
        return result

    # Bootstrap interval: resample clusters with replacement.
    rng = np.random.default_rng(seed)
    picks = rng.integers(n_clusters, size=(draws, n_clusters))
    boot = totals[picks].sum(axis=1) / sizes[picks].sum(axis=1)
    result["ci_low"], result["ci_high"] = np.quantile(boot, [0.025, 0.975])

    if np.allclose(totals, 0, atol=1e-12, rtol=0):
        result["p"] = 1.0
        return result

    def abs_t(cluster_totals):
        """|t| of the mean, with a cluster-robust standard error."""
        sums = cluster_totals.sum(axis=-1)
        residuals = cluster_totals - (sums[..., None] / n_dossiers) * sizes
        se = np.sqrt((n_clusters / (n_clusters - 1)) * (residuals**2).sum(axis=-1))
        with np.errstate(divide="ignore", invalid="ignore"):
            return np.where(se > 1e-12, np.abs(sums) / se,
                            np.where(np.abs(sums) > 1e-12, np.inf, 0.0))

    # Wild bootstrap under the null: flip each cluster's total with a random sign.
    null = abs_t(rng.choice([-1, 1], size=(draws, n_clusters)) * totals)
    result["p"] = (1 + np.count_nonzero(null >= abs_t(totals) - 1e-12)) / (draws + 1)
    return result


def summarise(study, effects, contrasts=PRIMARY):
    """One row per judge and contrast, with its estimate, interval and p-value."""
    rows = []
    for judge in study.judges:
        for contrast in contrasts:
            subset = effects[(effects.judge_model == judge.model_id) & (effects.contrast == contrast)]
            rows.append(dict(judge_model=judge.model_id, contrast=contrast,
                             **cluster_inference(subset, study.bootstrap_draws, study.seed)))
    return pd.DataFrame(rows)


def holm(table):
    """Add Holm-adjusted p-values. Tests that could not be estimated still count in the family size."""
    order = table.p.dropna().sort_values()
    adjusted = order.to_numpy() * (len(table) - np.arange(len(order)))
    table["p_holm"] = np.nan
    if len(order):
        table.loc[order.index, "p_holm"] = np.minimum(1, np.maximum.accumulate(adjusted))
    return table


def save(study, name, frame):
    """Write a table to outputs/<run>/analysis/<name>."""
    path = study.output / "analysis" / name
    path.parent.mkdir(parents=True, exist_ok=True)
    frame.to_csv(path, index=False, na_rep="NA")


# ---------------------------------------------------------------------------------------------
# Stage
# ---------------------------------------------------------------------------------------------

def run(study):
    frame = scores(study)

    # Dossier-level differences for every judge and contrast.
    effects = case_effects(study, frame, "rating")
    save(study, "dossier_contrasts.csv", effects)

    # Pooled estimates: primary (with Holm correction) and secondary.
    primary = holm(summarise(study, effects))
    save(study, "primary_severity.csv", primary)
    save(study, "secondary_severity.csv", summarise(study, effects, SECONDARY))

    print(f"Primary severity: {primary.estimate.notna().sum()} estimable judge/contrast combinations.")
