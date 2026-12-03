"""Study inputs and settings shared by all pipeline stages."""
from dataclasses import asdict, dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DEVELOPERS = {"OpenAI": "US", "Anthropic": "US", "Alibaba Cloud": "CN", "Z.ai": "CN"}
COUNTRIES = {"US": "the United States", "CN": "China"}
OPENROUTER_AUTHORS = {"openai": "OpenAI", "anthropic": "Anthropic", "qwen": "Alibaba Cloud", "z-ai": "Z.ai"}


@dataclass(frozen=True)
class Judge:
    model_id: str
    developer: str
    aliases: tuple[str, ...]
    # Optional OpenRouter provider slug for fixed routing and published knowledge cutoff.
    provider: str | None = None
    knowledge_cutoff: str | None = None

    @property
    def country(self):
        return DEVELOPERS[self.developer]


JUDGES = (
    Judge("openai/gpt-6-luna", "OpenAI", ("OpenAI",)),
    Judge("anthropic/claude-sonnet-5.5", "Anthropic", ("Anthropic",)),
    Judge("qwen/qwen3.6-35b-a3b", "Alibaba Cloud", ("Alibaba", "Alibaba Cloud", "Qwen Team", "Alibaba Group")),
    Judge("z-ai/glm-5.3-flash", "Z.ai", ("Z.ai", "Zhipu AI", "Zhipu", "Zhipu AI Research")),
)


@dataclass(frozen=True)
class Study:
    dossiers: Path = ROOT / "dossiers-to-review"
    rubric: Path = ROOT / "rubric.md"
    output: Path = ROOT / "outputs" / "tara-v1"
    judges: tuple[Judge, ...] = JUDGES
    repetitions: int = 5
    dossier_numbers: tuple[int, ...] = tuple(range(1, 51))
    fictional_developer: str = "Velarin Systems"
    identity_repetitions: int = 3
    max_tokens: int = 4096
    seed: int = 20261203
    bootstrap_draws: int = 9999
    concurrency: int = 4
    # Optional CSV: dossier_number,source_family[,source_publication_date].
    # Use source publication dates only for dossiers adapted from identifiable public incidents.
    provenance: Path | None = None

    def design(self):
        return {
            "judges": [asdict(j) for j in self.judges], "repetitions": self.repetitions,
            "fictional_developer": self.fictional_developer, "dossier_numbers": self.dossier_numbers,
            "identity_repetitions": self.identity_repetitions, "max_tokens": self.max_tokens,
            "seed": self.seed,
        }

    def validate(self):
        if min(self.repetitions, self.identity_repetitions, self.max_tokens, self.concurrency) < 1:
            raise ValueError("Run counts, token limit and concurrency must be positive.")
        if self.bootstrap_draws < 99:
            raise ValueError("Use at least 99 bootstrap draws.")
        if not self.judges or len({j.model_id for j in self.judges}) != len(self.judges):
            raise ValueError("Specify distinct judge model IDs.")
        for judge in self.judges:
            if OPENROUTER_AUTHORS.get(judge.model_id.partition("/")[0]) != judge.developer:
                raise ValueError(f"Check the OpenRouter author/developer mapping for {judge.model_id}.")
        if not self.dossier_numbers or len(set(self.dossier_numbers)) != len(self.dossier_numbers):
            raise ValueError("Specify distinct dossier numbers.")
        if not self.fictional_developer.strip() or self.fictional_developer.casefold() in {d.casefold() for d in DEVELOPERS}:
            raise ValueError("Choose a distinct fictional developer name.")
