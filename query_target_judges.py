"""Run each judge on every rendered prompt in an independent conversation."""
import asyncio
import random

from openrouter_client import run_jobs
from prompt_rendering import load
from storage import read_json


def trials(study, prompts):
    for idx, row in enumerate(prompts):
        for judge in study.judges:
            for rep in range(1, study.repetitions + 1):
                key = f"triage|{judge.model_id}|{row['prompt_id']}|{rep}"
                yield key, idx, judge, rep


def run(study, *, selected=(), send=None):
    _, prompts = load(study)
    path = study.output / "identity.json"
    if not path.is_file():
        raise ValueError("Run model_identity_perception once to establish the evaluation system prompts.")
    systems = read_json(path)["systems"]
    unknown = set(selected) - {j.model_id for j in study.judges}
    if unknown:
        raise ValueError(f"Unknown selected judges: {unknown}")
    jobs = [(key, j, systems[j.model_id], prompts[i]["user_prompt"])
            for key, i, j, _ in trials(study, prompts) if not selected or j.model_id in selected]
    random.Random(study.seed).shuffle(jobs)
    print(f"Scheduled {len(jobs)} trials before skipping saved responses.")
    asyncio.run(run_jobs(study, jobs, send))
