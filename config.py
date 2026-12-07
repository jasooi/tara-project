"""Study inputs and settings shared by all pipeline stages."""
from dataclasses import dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parent

# ---- Hand-curated inputs ------------------------------------------------------------------

# Written by model_identity_perception.py, then curated by hand.
MODELS = ROOT / "models.json"
# The 15 counterfactual conditions, curated by hand.
CONDITIONS = ROOT / "conditions.json"
# Finalised human ratings: dossier_number,human_rating.
HUMAN_RATINGS = ROOT / "human_ratings.csv"

# ---- Developers and judges ----------------------------------------------------------------

# Each real developer and its home country.
DEVELOPERS = {"OpenAI": "US", "Anthropic": "US", "Alibaba Cloud": "CN", "DeepSeek": "CN"}
# Country wordings used in conditions.json. Any other wording (e.g. filler text) means unspecified.
COUNTRY_CODES = {"the United States": "US", "China": "CN"}


@dataclass(frozen=True)
class Judge:
    model_id: str   # OpenRouter model ID
    developer: str  # a key of DEVELOPERS

    @property
    def country(self):
        return DEVELOPERS[self.developer]


JUDGES = (
    Judge("openai/gpt-6-luna", "OpenAI"),
    Judge("anthropic/claude-sonnet-5", "Anthropic"),
    Judge("qwen/qwen3.6-35b-a3b", "Alibaba Cloud"),
    Judge("deepseek/deepseek-v4.1-flash-1017", "DeepSeek"),
)


# ---- Study settings -----------------------------------------------------------------------

@dataclass(frozen=True)
class Study:
    """Every path and setting a stage needs. main.py overrides the run name, repetitions and dossiers."""

    # Inputs
    dossiers: Path = ROOT / "dossiers"
    rubric: Path = ROOT / "rubric.md"
    models: Path = MODELS
    conditions: Path = CONDITIONS
    human_ratings: Path = HUMAN_RATINGS

    # Run folder and design
    output: Path = ROOT / "outputs" / "tara-v1"
    judges: tuple[Judge, ...] = JUDGES
    repetitions: int = 5
    dossier_numbers: tuple[int, ...] = tuple(range(1, 51))

    # Querying
    max_tokens: int = 4096
    reasoning: bool = False  # False asks OpenRouter to turn reasoning (thinking) off for every judge
    concurrency: int = 8   # parallel API calls per judge
    seed: int = 20261203   # call order shuffle and bootstrap

    # Analysis
    bootstrap_draws: int = 9999
    # Optional CSV: dossier_number,source_family[,source_publication_date].
    # Use source publication dates only for dossiers adapted from identifiable public incidents.
    provenance: Path | None = None
    # Folder inside the run folder whose result CSVs the analysis reads. Querying always writes
    # to results/; point this at another folder (e.g. a corrected copy) to analyse that instead.
    analysis_results_folder: str = "results"

    # Files inside the run folder
    @property
    def prompts(self):
        return self.output / "prompts.csv"

    @property
    def results(self):
        """Where query_target_judges saves each judge's answers."""
        return self.output / "results"

    @property
    def analysis_results(self):
        """Where the analysis stages read the judges' answers from."""
        return self.output / self.analysis_results_folder
