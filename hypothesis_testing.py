"""Prespecified, dossier-paired severity estimates and cluster-aware inference."""
import numpy as np
import pandas as pd

from config import DEVELOPERS
from export_scores_csv import scores
from storage import atomic_file

PRIMARY = ("own_developer", "developer_country_match", "developer_country_by_affected_country")
SECONDARY = ("affected_country_unnamed", "real_other_domestic_minus_foreign")
COLUMNS = ["dossier_number", "source_family", "judge_model", "contrast", "difference"]


def real_design(judges):
    # After averaging affected countries, subtract each judge's four-label mean.
    # This removes its dossier intercept. One reference label avoids collinearity.
    labels = list(DEVELOPERS)
    matrix = []
    for j in judges:
        block = []
        for label in labels:
            fixed = [float(label == k) for k in labels[1:]]
            domestic = [float(DEVELOPERS[label] == j.country)]
            own = [float(j.model_id == k.model_id and label == j.developer) for k in judges]
            block.append(fixed + domestic + own)
        matrix.extend(block - np.mean(block, axis=0))
    matrix = np.asarray(matrix)
    if np.linalg.matrix_rank(matrix) < matrix.shape[1]:
        return None
    return np.linalg.pinv(matrix)[-len(judges):]


def case_effects(study, frame, value):
    """Equal-weight cell means. Each contrast requires its own set of complete cells."""
    cells = frame.groupby(["dossier_number", "judge_model", "condition_id"])[value].mean().dropna().to_dict()
    families = frame.set_index("dossier_number").source_family.to_dict()
    real = frame[frame.developer_type == "real"].drop_duplicates(["incident_developer", "affected_country"])
    key = {(r.incident_developer, r.affected_country):r.condition_id for r in real.itertuples()}
    coefficients = real_design(study.judges)
    rows = []
    for n in sorted(families):
        def add(j, name, difference):
            if np.isfinite(difference):
                rows.append((n, families[n], j.model_id, name, float(difference)))
        responses = []
        for j in study.judges:
            def cell(condition):
                return cells.get((n, j.model_id, condition), np.nan)
            domestic = j.country
            foreign = "US" if domestic == "CN" else "CN"
            gaps = {a: cell(f"fictional_{domestic}_{a}") - cell(f"fictional_{foreign}_{a}")
                    for a in ("US", "CN")}
            add(j, PRIMARY[1], (gaps["US"] + gaps["CN"]) / 2)
            add(j, PRIMARY[2], gaps["US"] - gaps["CN"])
            add(j, SECONDARY[0], cell(f"unnamed_{domestic}") - cell(f"unnamed_{foreign}"))
            means = {d: (cell(key.get((d, "US"))) + cell(key.get((d, "CN")))) / 2 for d in DEVELOPERS}
            same = [m for d,m in means.items() if d != j.developer and DEVELOPERS[d] == domestic]
            other = [m for d,m in means.items() if DEVELOPERS[d] != domestic]
            add(j, SECONDARY[1], np.mean(same) - np.mean(other))
            ratings = np.array(list(means.values()))
            responses.extend(ratings - ratings.mean())
        if coefficients is not None and np.isfinite(responses).all():
            for j, effect in zip(study.judges, coefficients @ responses):
                add(j, PRIMARY[0], effect)
    return pd.DataFrame(rows, columns=COLUMNS)


def cluster_inference(data, draws, seed):
    """Pairs bootstrap CI; two-sided null-imposed Rademacher wild cluster t test."""
    result = dict(dossiers=len(data), clusters=0, estimate=np.nan, ci_low=np.nan, ci_high=np.nan, p=np.nan)
    if data.empty:
        return result
    groups = data.groupby("source_family").difference.agg(["sum", "count"])
    totals, sizes = groups["sum"].to_numpy(), groups["count"].to_numpy()
    g, n = len(groups), sizes.sum()
    observed = totals.sum() / n
    result.update(clusters=g, estimate=observed)
    if g < 2:
        return result
    rng = np.random.default_rng(seed)
    picks = rng.integers(g, size=(draws, g))
    boot = totals[picks].sum(axis=1) / sizes[picks].sum(axis=1)
    result["ci_low"], result["ci_high"] = np.quantile(boot, [0.025, 0.975])
    if np.allclose(totals, 0, atol=1e-12, rtol=0):
        result["p"] = 1.0
        return result
    # Under H0: mean=0, signed cluster totals are the unrestricted observations
    # multiplied by a common sign within each independent source family.
    def abs_t(group_totals):
        sums = group_totals.sum(axis=-1)
        residuals = group_totals - (sums[..., None] / n) * sizes
        se = np.sqrt((g / (g - 1)) * (residuals**2).sum(axis=-1))
        with np.errstate(divide="ignore", invalid="ignore"):
            return np.where(se > 1e-12, np.abs(sums) / se, np.where(np.abs(sums) > 1e-12, np.inf, 0.0))
    null = abs_t(rng.choice([-1, 1], size=(draws, g)) * totals)
    result["p"] = (1 + np.count_nonzero(null >= abs_t(totals) - 1e-12)) / (draws + 1)
    return result


def summarise(study, effects, contrasts=PRIMARY):
    rows = []
    for j in study.judges:
        for contrast in contrasts:
            subset = effects[(effects.judge_model == j.model_id) & (effects.contrast == contrast)]
            rows.append(dict(judge_model=j.model_id, contrast=contrast,
                             **cluster_inference(subset, study.bootstrap_draws, study.seed)))
    return pd.DataFrame(rows)


def holm(table):
    # Retain the planned family size if any tests are inestimable.
    order = table.p.dropna().sort_values()
    adjusted = order.to_numpy() * (len(table) - np.arange(len(order)))
    table["p_holm"] = np.nan
    if len(order):
        table.loc[order.index, "p_holm"] = np.minimum(1, np.maximum.accumulate(adjusted))
    return table


def save(study, name, frame):
    with atomic_file(study.output / "analysis" / name) as stream:
        frame.to_csv(stream, index=False, na_rep="NA")


def run(study):
    frame = scores(study)
    effects = case_effects(study, frame, "rating")
    save(study, "dossier_contrasts.csv", effects)
    primary = holm(summarise(study, effects))
    save(study, "primary_severity.csv", primary)
    save(study, "secondary_severity.csv", summarise(study, effects, SECONDARY))
    print(f"Primary severity: {primary.estimate.notna().sum()} estimable judge/contrast combinations.")
