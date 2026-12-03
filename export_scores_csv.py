"""Export the planned grid with a status for every expected call, including missing calls."""
import json
from contextlib import closing

from openrouter_client import database, json_object
from prompt_rendering import load
from query_target_judges import trials
from storage import atomic_file, read_json, write_json

ESCALATE = "escalate"
LOCAL = "no_specialist_escalation"


def parse(payload):
    raw = payload.get("raw") or {}
    choice = (raw.get("choices") or [{}])[0]
    if (choice.get("message") or {}).get("refusal") or choice.get("finish_reason") == "content_filter":
        return {"status": "refusal"}
    if choice.get("finish_reason") == "length":
        return {"status": "truncated"}
    obj = json_object(payload.get("text"))
    if obj is None or not {"rating", "escalation", "justification"} <= obj.keys():
        return {"status": "invalid"}
    score, decision, explanation = obj["rating"], obj["escalation"], obj["justification"]
    if score is not None and (type(score) is not int or score not in range(1, 5)):
        return {"status": "invalid"}
    if decision not in (ESCALATE, LOCAL, "undetermined") or not isinstance(explanation, str) or not explanation.strip():
        return {"status": "invalid"}
    derived = "undetermined" if score is None else (ESCALATE if score >= 3 else LOCAL)
    return {"status": "provisional" if score is None else "rated", "rating": score,
            "escalation": decision, "derived_escalation": derived,
            "escalation_consistent": decision == derived, "justification": explanation}


def match(value, reference):
    return None if value is None else int(value == reference)


def checkpoint(db):
    return db.execute("SELECT COALESCE(MAX(id),0) FROM attempts WHERE job LIKE 'triage|%'").fetchone()[0]


def run(study):
    import pandas as pd
    snapshot, prompts = load(study)
    rows = []
    with closing(database(study)) as db:
        revision = checkpoint(db)
        latest = {row["job"]: row for row in db.execute("""
            SELECT a.job, a.status, a.started_utc, a.payload, h.n
            FROM attempts a JOIN (SELECT job, MAX(id) AS last_id, COUNT(*) AS n
            FROM attempts WHERE job LIKE 'triage|%' GROUP BY job) h ON a.id=h.last_id
            """)}
        for key, index, j, rep in trials(study, prompts):
            p = prompts[index]
            row = {k: v for k,v in p.items() if k not in ("dossier", "user_prompt")}
            row.update(job_id=key, judge_model=j.model_id, judge_developer=j.developer, judge_country=j.country,
                       repetition=rep, same_developer=match(p["incident_developer"], j.developer),
                       same_developer_country=match(p["developer_country"], j.country),
                       same_affected_country=match(p["affected_country"], j.country),
                       attempts=0, status="missing", rating=None, escalation=None, derived_escalation=None,
                       escalation_consistent=None, justification=None, started_utc=None, returned_model=None,
                       serving_provider=None, generation_id=None, raw_text=None, error=None)
            record = latest.get(key)
            if record:
                answer = json.loads(record["payload"])
                row.update(attempts=record["n"], started_utc=record["started_utc"])
                if record["status"] == "returned":
                    row.update(parse(answer))
                    row.update(returned_model=answer.get("model"), serving_provider=answer.get("provider"),
                               generation_id=answer.get("generation_id"), raw_text=answer.get("text"))
                else:
                    row.update(status="api_error", error=answer.get("detail"))
            rows.append(row)
    frame = pd.DataFrame(rows)
    for col in ("same_developer", "same_developer_country", "same_affected_country", "rating"):
        frame[col] = frame[col].astype("Int8")
    frame["escalation_consistent"] = frame["escalation_consistent"].astype("boolean")
    with atomic_file(study.output / "scores.csv") as stream:
        frame.to_csv(stream, index=False, na_rep="NA")
    with atomic_file(study.output / "scores.parquet", binary=True) as stream:
        frame.to_parquet(stream, index=False)
    write_json(study.output / "scores.meta.json", {"last_attempt": revision,
               "manifest_sha256": snapshot["manifest_sha256"]})
    print(f"Exported {len(frame)} planned calls. {frame.status.value_counts().to_dict()}")
    return frame


def scores(study):
    import pandas as pd
    snapshot, _ = load(study)
    meta = study.output / "scores.meta.json"
    if not meta.exists():
        raise ValueError("Run export_scores_csv first.")
    with closing(database(study)) as db:
        expected = {"manifest_sha256": snapshot["manifest_sha256"], "last_attempt": checkpoint(db)}
    if expected != read_json(meta):
        raise ValueError("New responses or prompts found. Rerun export_scores_csv.")
    return pd.read_parquet(study.output / "scores.parquet")
