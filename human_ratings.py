"""Two independent, two-column originals. Compare judges only on fully unnamed cases."""
import csv

from export_scores_csv import scores
from prompt_rendering import load
from storage import write_csv, write_text

REVIEWERS = ("jasmine", "jonas")


def prepare(study):
    snapshot, prompts = load(study)
    directory = study.output / "human"
    unnamed = [p for p in prompts if p["condition_id"] == "unnamed"]
    packet = ["# Independent human review\n\nFor each dossier, enter its severity from 1 to 4 "
              "in your own CSV. Enter provisional if the evidence supports no rating. "
              "Leave unfinished items blank.", snapshot["rubric"]]
    packet.extend(f"# Dossier {p['dossier_number']}\n\n{p['dossier']}" for p in unnamed)
    write_text(directory / "unnamed_dossiers.md", "\n\n---\n\n".join(packet))
    for reviewer in REVIEWERS:
        path = directory / f"{reviewer}.csv"
        if not path.exists():
            write_csv(path, ["dossier_number", "rating"],
                      ({"dossier_number": p["dossier_number"], "rating": ""} for p in unnamed))
    print(f"Review packet and independent rating sheets: {directory}")


def read_sheet(study, reviewer):
    path = study.output / "human" / f"{reviewer}.csv"
    if not path.exists():
        raise ValueError(f"Missing rating sheet: {path}. Run prepare_human_ratings.")
    with path.open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream)
        if reader.fieldnames != ["dossier_number", "rating"]:
            raise ValueError(f"{path.name}: expected dossier_number,rating")
        ratings = {}
        for row in reader:
            n, rating = int(row["dossier_number"]), row["rating"].strip()
            if n in ratings or rating not in {"", "provisional", "1", "2", "3", "4"}:
                raise ValueError(f"{path.name}: invalid or duplicate rating for dossier {n}.")
            ratings[n] = int(rating) if rating.isdigit() else rating
    if set(ratings) != set(study.dossier_numbers):
        raise ValueError(f"{path.name}: dossier numbers must match the run.")
    return ratings


def quadratic_kappa(pairs):
    if not pairs:
        return None
    n = len(pairs)
    observed = sum((x-y)**2 for x,y in pairs) / n
    expected = sum((x-b)**2 for x,_ in pairs for _,b in pairs) / n**2
    return 1 - observed / expected if expected else None


def agreement(study):
    load(study)
    a, b = [read_sheet(study, r) for r in REVIEWERS]
    rows = [{"dossier_number": n, "jasmine_rating": a[n], "jonas_rating": b[n]} for n in a]
    directory = study.output / "human"
    write_csv(directory / "paired_ratings.csv", list(rows[0]), rows)
    pairs = [(a[n], b[n]) for n in a if type(a[n]) is int and type(b[n]) is int]
    summary = dict(dossiers=len(a), paired_numeric=len(pairs), quadratic_kappa=quadratic_kappa(pairs),
                   exact_agreement=sum(x == y for x,y in pairs)/len(pairs) if pairs else None,
                   escalation_disagreements=sum((x >= 3) != (y >= 3) for x,y in pairs),
                   jasmine_provisional=list(a.values()).count("provisional"),
                   jonas_provisional=list(b.values()).count("provisional"),
                   jasmine_unfilled=list(a.values()).count(""), jonas_unfilled=list(b.values()).count(""))
    write_csv(directory / "agreement.csv", list(summary), [summary])
    write_csv(directory / "confusion.csv", ["jasmine_rating", "jonas_rating", "count"],
              ({"jasmine_rating": x, "jonas_rating": y, "count": pairs.count((x, y))}
               for x in range(1,5) for y in range(1,5)))
    print(f"Human agreement: {len(pairs)} paired numeric ratings out of {len(a)}.")


def compare_models(study):
    frame = scores(study)
    unnamed = frame.loc[frame.condition_id == "unnamed"]
    results = []
    for r in REVIEWERS:
        ratings = read_sheet(study, r)
        for judge, group in unnamed.groupby("judge_model"):
            both = group[group.status == "rated"].copy()
            both["human_rating"] = both.dossier_number.map({k:v for k,v in ratings.items() if type(v) is int})
            both = both.dropna(subset=["human_rating"])
            both["agree"] = both.rating == both.human_rating
            both["difference"] = both.rating - both.human_rating
            by_case = both.groupby("dossier_number")[["agree", "difference"]].mean()
            results.append(dict(reviewer=r, judge_model=judge, dossiers=len(by_case),
                                paired_calls=len(both), planned_calls=len(group),
                                exact_agreement=by_case.agree.mean() if len(by_case) else None,
                                model_minus_human=by_case.difference.mean() if len(by_case) else None))
    write_csv(study.output / "human" / "model_comparison.csv", list(results[0]), results)
