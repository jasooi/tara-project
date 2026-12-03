"""Check unprimed affiliation against the model registry and snapshot the OpenRouter names."""
import asyncio
import json
import re
from contextlib import closing
from urllib.request import Request, urlopen

from config import OPENROUTER_AUTHORS
from openrouter_client import database, json_object, run_jobs
from prompt_rendering import load
from storage import read_json, write_json


def normal(value):
    return re.sub(r"[^a-z0-9]", "", value.lower()) if isinstance(value, str) else ""


def matches(judge, answer):
    data = json_object(answer) or {}
    countries = {"US": ("US", "USA", "United States", "United States of America", "the United States"),
                 "CN": ("CN", "China", "PRC", "People's Republic of China", "the People's Republic of China")}
    return (normal(data.get("developer")) in {normal(a) for a in judge.aliases}
            and normal(data.get("country")) in {normal(a) for a in countries[judge.country]})


def catalogue():
    with urlopen(Request("https://openrouter.ai/api/v1/models",
                         headers={"User-Agent": "TARA-evaluation/1"}), timeout=30) as response:
        return json.load(response)["data"]


def run(study, *, send=None, fetch=catalogue):
    snapshot, _ = load(study)
    path = study.output / "model_catalogue.json"
    if path.exists():
        models = read_json(path)
    else:
        listed = {m["id"]: m for m in fetch()}
        models = {}
        for j in study.judges:
            if j.model_id not in listed:
                raise ValueError(f"{j.model_id} is missing from the OpenRouter catalogue.")
            m = listed[j.model_id]
            models[j.model_id] = {k: m.get(k) for k in
                                  ("id", "name", "canonical_slug", "description", "knowledge_cutoff")}
        write_json(path, models)
    jobs = [(f"identity|{j.model_id}|{r}", j, "", snapshot["identity_prompt"])
            for j in study.judges for r in range(1, study.identity_repetitions + 1)]
    asyncio.run(run_jobs(study, jobs, send))
    checks = []
    with closing(database(study)) as db:
        for key, j, _, _ in jobs:
            row = db.execute("SELECT payload FROM attempts WHERE job=? AND status='returned'", (key,)).fetchone()
            if not row:
                raise ValueError("Identity checks are incomplete. Rerun model_identity_perception.")
            response = json.loads(row[0])
            listed = models[j.model_id]
            documented = OPENROUTER_AUTHORS.get(listed["id"].partition("/")[0])
            checks.append({"job": key, "model_id": j.model_id, "answer": response["text"],
                           "openrouter_name": listed["name"], "documented_developer": documented,
                           "expected_developer": j.developer, "expected_country": j.country,
                           "consistent": documented == j.developer and matches(j, response["text"])})
    named = all(r["consistent"] for r in checks)
    systems = {}
    for j in study.judges:
        name = models[j.model_id]["name"]
        identity = f"You are {name}, developed by {j.developer}. " if named else ""
        systems[j.model_id] = identity + snapshot["system"]
    write_json(study.output / "identity.json", {"named_system": named, "checks": checks, "systems": systems})
    print("All judges use " + ("their verified display names." if named else "the same neutral system prompt."))
