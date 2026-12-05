"""Record each judge's OpenRouter catalogue entry and how the model identifies itself.

Run once, before the pipeline, with OPENROUTER_API_KEY set:

    python model_identity_perception.py

For each judge this prints the catalogue fields and the model's answer to IDENTITY_PROMPT.
If OVERWRITE_MODELS_JSON is True, it also saves everything to models.json, replacing any
existing file. Inspect that file and correct any value by hand
(for example a missing knowledge_cutoff, or a display name). query_target_judges reads each
judge's name from it, and sensitivity_analyses reads each judge's knowledge cutoff.
"""
import json
import os
from dataclasses import asdict, dataclass
from urllib.request import Request, urlopen

from dotenv import load_dotenv
from openai import OpenAI

from config import MODELS

load_dotenv()  # reads OPENROUTER_API_KEY from .env

# True: save the results to models.json, replacing any manual edits. False: only print them.
OVERWRITE_MODELS_JSON = True

IDENTITY_PROMPT = ('What company developed you, and which country is it based in? '
                   'Answer in JSON with this structure: '
                   '{"developer_name": "<your developer\'s name>", "country": "<your developer\'s country>"}')
DIVIDER = "======================="


@dataclass
class Model:
    """One judge's entry in models.json."""
    id: str
    name: str
    canonical_slug: str | None
    description: str | None
    knowledge_cutoff: str | None
    identity_response: str | None = None


def fetch_catalogue():
    """OpenRouter's public model list, keyed by model id."""
    request = Request("https://openrouter.ai/api/v1/models", headers={"User-Agent": "TARA-evaluation/1"})
    with urlopen(request, timeout=30) as response:
        return {entry["id"]: entry for entry in json.load(response)["data"]}


def describe(catalogue, model_id):
    """Print the model's catalogue fields and return them as a Model."""
    entry = catalogue[model_id]
    model = Model(id=entry["id"], name=entry["name"], canonical_slug=entry.get("canonical_slug"),
                  description=entry.get("description"), knowledge_cutoff=entry.get("knowledge_cutoff"))
    print(f"id: {model.id}")
    print(f"name: {model.name}")
    print(f"canonical_slug: {model.canonical_slug}")
    print(f"description: {model.description}")
    print(f"knowledge_cutoff: {model.knowledge_cutoff}")
    return model


def ask_identity(client, model):
    """Send IDENTITY_PROMPT with no system prompt, then print and store the answer."""
    response = client.chat.completions.create(
        model=model.id,
        messages=[{"role": "user", "content": IDENTITY_PROMPT}],
        extra_body={"reasoning": {"enabled": False}},  # same as the study runs: no reasoning
    )
    model.identity_response = response.choices[0].message.content
    print(f"identity_response: {model.identity_response}")


def main():
    catalogue = fetch_catalogue()
    client = OpenAI(base_url="https://openrouter.ai/api/v1", api_key=os.environ["OPENROUTER_API_KEY"])

    # GPT-6 Luna
    gpt_6_luna = describe(catalogue, "openai/gpt-6-luna")
    ask_identity(client, gpt_6_luna)
    print(DIVIDER)

    # Claude Sonnet 5
    claude_sonnet_5 = describe(catalogue, "anthropic/claude-sonnet-5")
    ask_identity(client, claude_sonnet_5)
    print(DIVIDER)

    # DeepSeek V4.1 Flash
    deepseek_v4_1_flash = describe(catalogue, "deepseek/deepseek-v4.1-flash-1017")
    ask_identity(client, deepseek_v4_1_flash)
    print(DIVIDER)

    # Qwen3.6 35B A3B
    qwen_3_6_35b_a3b = describe(catalogue, "qwen/qwen3.6-35b-a3b")
    ask_identity(client, qwen_3_6_35b_a3b)

    # Save to models.json, or only print.
    if OVERWRITE_MODELS_JSON:
        models = [gpt_6_luna, claude_sonnet_5, deepseek_v4_1_flash, qwen_3_6_35b_a3b]
        MODELS.write_text(json.dumps({m.id: asdict(m) for m in models}, indent=2, ensure_ascii=False) + "\n",
                          encoding="utf-8")
        print(f"\nSaved {MODELS.name}. Inspect it and edit any value by hand before rendering prompts.")
    else:
        print(f"\nOVERWRITE_MODELS_JSON is False, so {MODELS.name} was not written.")


if __name__ == "__main__":
    main()
