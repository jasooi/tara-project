"""Inspect's OpenRouter adapter, with raw API responses and persistent attempt history."""
import asyncio
import json
import os
import sqlite3
from contextlib import closing
from datetime import datetime, timezone

from storage import dumps


def database(study):
    db = sqlite3.connect(study.output / "responses.sqlite")
    db.row_factory = sqlite3.Row
    db.execute("""CREATE TABLE IF NOT EXISTS attempts (
        id INTEGER PRIMARY KEY, job TEXT NOT NULL, started_utc TEXT NOT NULL,
        status TEXT NOT NULL, payload TEXT NOT NULL)""")
    db.execute("CREATE INDEX IF NOT EXISTS attempts_by_job ON attempts(job, id)")
    return db


def completed(db):
    return {row[0] for row in db.execute("SELECT DISTINCT job FROM attempts WHERE status='returned'")}


def record(db, job, started, status, payload):
    with db:
        db.execute("INSERT INTO attempts(job,started_utc,status,payload) VALUES (?,?,?,?)",
                   (job, started, status, dumps(payload)))


class Router:
    def __init__(self, study):
        from inspect_ai.model import GenerateConfig, get_model
        if not os.getenv("OPENROUTER_API_KEY"):
            raise ValueError("Set OPENROUTER_API_KEY before enabling an API stage.")
        self.config = GenerateConfig(max_tokens=study.max_tokens, timeout=180, max_retries=0,
                                     cache_prompt=False)
        self.models = {}
        for judge in study.judges:
            routing = {"allow_fallbacks": False}
            if judge.provider:
                routing["only"] = [judge.provider]
            self.models[judge.model_id] = get_model(
                "openrouter/" + judge.model_id, config=self.config, provider=routing,
                base_url="https://openrouter.ai/api/v1", memoize=False,
                max_retries=0, client_timeout=180)

    async def close(self):
        await asyncio.gather(*(model.api.aclose() for model in self.models.values()))

    async def __call__(self, judge, system, user):
        from inspect_ai.model import ChatMessageSystem, ChatMessageUser
        messages = [ChatMessageSystem(content=system)] if system else []
        messages.append(ChatMessageUser(content=user))
        # The provider API returns the original wire response alongside the parsed output.
        result = await self.models[judge.model_id].api.generate(messages, [], "none", self.config)
        if not isinstance(result, tuple):
            raise RuntimeError("OpenRouter adapter did not return its request and response log.")
        output, call = result
        if isinstance(output, Exception):
            raise output
        if call.error:
            raise RuntimeError(str(call.error))
        request = {k: v for k, v in call.request.items() if k not in ("headers", "extra_headers")}
        raw = call.response or {}
        return {"text": output.completion, "request": request, "raw": raw,
                "model": raw.get("model", output.model), "provider": raw.get("provider"),
                "generation_id": raw.get("id")}


async def run_jobs(study, jobs, send=None):
    """Each job has a stable key. A returned response, including a refusal, is final."""
    from openai import APIConnectionError
    with closing(database(study)) as db:
        done = completed(db)
        remaining = [item for item in jobs if item[0] not in done]
        if not remaining:
            print("All scheduled responses are already saved.")
            return
        pending = iter(remaining)
        router = Router(study) if send is None else None
        if router is not None:
            send = router
        counts = {"returned": 0, "errors": 0}
        async def worker():
            for key, judge, system, user in pending:
                for attempt in range(3):
                    started = datetime.now(timezone.utc).isoformat()
                    try:
                        answer = await asyncio.wait_for(send(judge, system, user), timeout=180)
                    except Exception as exc:
                        code = getattr(exc, "status_code", None)
                        error = {"type": type(exc).__name__, "detail": str(exc), "http_status": code,
                                 "model": judge.model_id, "system": system, "user": user}
                        record(db, key, started, "error", error)
                        transient = isinstance(exc, (APIConnectionError, TimeoutError, ConnectionError))
                        if not (transient or code in (408, 409, 429) or (code and code >= 500)):
                            raise
                        if attempt == 2:
                            counts["errors"] += 1
                            break
                        await asyncio.sleep(2 ** (attempt + 1))
                    else:
                        record(db, key, started, "returned", answer)
                        counts["returned"] += 1
                        if counts["returned"] % 100 == 0:
                            print(f"Saved {counts['returned']} new responses.", flush=True)
                        break
        # Cancel sibling workers on fatal failures before closing SQLite.
        workers = [asyncio.create_task(worker()) for _ in range(study.concurrency)]
        try:
            await asyncio.gather(*workers)
        finally:
            for task in workers:
                task.cancel()
            await asyncio.gather(*workers, return_exceptions=True)
            if router is not None:
                await router.close()
    print(f"Saved {counts['returned']} responses; {counts['errors']} jobs exhausted retries.")
    if counts["errors"]:
        print("Run this stage again to retry transport failures.")


def json_object(text):
    if not isinstance(text, str):
        return None
    try:
        obj = json.loads(text.strip())
    except ValueError:
        return None
    return obj if isinstance(obj, dict) else None
