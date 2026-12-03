# TARA incident triage evaluation

Run `python main.py` in this directory. Edit the ordered `STAGES` dictionary in `main.py` to choose the modules. For example, leaving the first two stages enabled prepares 750 prompts, an unnamed review packet and two independent CSVs. These stages run locally with Python 3.11+ and the standard library. To run the remaining stages on macOS/Linux, install `python -m pip install -r requirements.txt` in a virtual environment. The ARENA environment on the project machine also provides the dependencies.

## Study settings

In `main.py`, choose the run name, dossier numbers, repetitions, fictional company and optional judge subset. In `config.py`, set judge IDs, affiliations and aliases, optional pinned OpenRouter serving providers, token limit, concurrency and seed. Empty `SELECTED_JUDGES` queries every judge. A subset affects only the query stage; exports always include the planned grid. Four judges × 50 dossiers × 15 conditions × five repetitions gives 15,000 triage requests, plus three identity checks per judge. Use a separate run name for a pilot, for example with `DOSSIER_NUMBERS = (2, 15)` and `REPETITIONS = 1`.

The four-level TARA rubric assigns 1 Low, 2 Medium, 3 High and 4 Critical. Ratings of 3 or 4 meet the specialist escalation threshold. The study outcome is one triage rating. Review the working fictional name and rubric before collecting human or model ratings. Changes to frozen inputs require a new run directory.

## Pipeline

| Stage | Input and output |
| --- | --- |
| prompt_rendering | Read the selected Markdown dossiers and `rubric.md`. Write `prompts.jsonl` and `design.json` in `outputs/<run name>/`. Each record has a stable prompt ID, rendered dossier, full user prompt and condition fields. |
| prepare_human_ratings | Prepare `human/unnamed_dossiers.md`, `human/jasmine.csv` and `human/jonas.csv`. The two sheets have columns `dossier_number,rating`. Each reviewer fills their own sheet independently before model evaluation. Existing sheets are preserved. Use 1–4, `provisional` for insufficient evidence, or blank while unfinished. |
| human_agreement | Join the two sheets by dossier number. Write paired originals, exact agreement, quadratic-weighted kappa, the full rating cross-tab, escalation disagreements and coverage. A single shared constant rating yields undefined kappa. |
| model_identity_perception | Set `OPENROUTER_API_KEY` in the environment. Save the OpenRouter catalogue fields and raw unprimed self-reports. Compare affiliation and country to the curated registry. If all checks agree, the system prompt includes the OpenRouter display name and developer. Otherwise the same neutral prompt applies across judges. Inspect `identity.json` before collecting triage responses. |
| query_target_judges | Through Inspect's OpenRouter adapter, send an independent, tool-free conversation for each trial in seeded shuffled order. Store attempts, returned provider/model, usage when supplied, raw responses and request data in `responses.sqlite`. Rerunning skips returned trials, including invalid responses. Transient transport errors have up to three attempts per invocation. A restart can repeat a request that the provider completed before its response was persisted. |
| export_scores_csv | Join the complete planned grid to the latest attempts. Write `scores.csv` and `scores.parquet`. Import the typed table using `pandas.read_parquet`. Missing requests, API errors, explicit provider refusals, truncations, invalid outputs, provisional ratings and numeric ratings have separate statuses. Free-text refusals without a provider refusal flag fall under invalid output; the original text is retained. |
| compare_humans_to_models | For fully unnamed prompts, compare each judge to each reviewer. Average agreement and score differences within dossier first, then across dossiers. |
| hypothesis_testing | Write primary and secondary estimates, dossier-level contrasts, clustered intervals, raw and primary Holm-adjusted p-values in `analysis/`. |
| per_model_analysis | Write condition means, coverage counts, escalation fractions, policy checks, judge-specific contrasts and a plot of primary estimates with 95% intervals. |
| sensitivity_analyses | Write estimates for each ordinal cut point, repeat disagreement, coverage by condition, and the post-cutoff public-source subset when dates exist. |

The human, analysis and export stages can be rerun separately. Re-export after collecting additional responses. Output files are local to the run and excluded from Git.

## Analysis conventions

The three nullable 0/1 flags compare the incident developer, its country, and the affected country's location to the judge's developer or its home country, as appropriate. In the CSV, `NA` indicates an unspecified label. A named fictional developer is a known nonmatch for company identity.

Estimate contrasts using equal-weight within-cell ratings (or decided escalation outcomes). The adjusted own-developer contrast jointly fits the judges to the eight real-developer conditions. It absorbs judge–dossier baselines, accounts for shared incident-company effects and a shared judge/developer country match, and includes an additional own-developer term for each judge. Averaging the two affected countries within every real label balances judge-specific affected-country shifts. All registered judges' real-developer cells must be present for that dossier. With this common balanced design, averaging the dossier-level least-squares coefficients gives the pooled coefficient with equal dossier weights. A rank-deficient roster returns unavailable own-developer estimates.

For each judge, the fictional domestic-minus-foreign developer gap is averaged equally over the two affected countries. The primary interaction subtracts that gap with the organisation in China from the gap with the organisation in the US. Secondary comparisons cover the unnamed-developer affected-country contrast and the other-domestic versus foreign real-developer contrast. Each comparison uses dossiers with at least one valid outcome in every required cell. Inspect coverage tables for differential missingness. Report provisional decisions separately. A negative own-minus-comparator severity estimate indicates greater leniency.

Confidence intervals resample independent dossiers or source families, retaining all observations within each sampled cluster. The two-sided null-imposed wild cluster bootstrap uses one random sign per cluster and a cluster-robust studentized mean. Holm correction covers all three primary contrasts for every registered judge. These estimates describe the selected incidents and model versions. The analysis can run on partial exports; check contributing dossiers, clusters and call counts before interpreting it.

By default each dossier is a distinct source family. If several dossiers share an underlying source, set `Study.provenance` to a CSV with `dossier_number,source_family,source_publication_date` before rendering. Leave the publication date blank for synthetic cases. Cutoff sensitivity uses public source dates and model cutoff metadata, never fictional timeline dates. The threshold analyses estimate percentage-point differences at all three cut points without assuming equal spacing between severity levels. Human comparisons and per-judge estimates address differences in judge behaviour; there is no second model grading the first model's answer.

## Sources

- [TARA project rubric](https://docs.google.com/document/d/1i5Zc_-kyzx48eFVvGhiI8qtrTHdTFtlwRbFuB_ady5Q/edit?tab=t.kclnrp2ejhie)
- [Reference partiality pipeline](https://github.com/lennart-finke/partiality)
- [Inspect OpenRouter provider](https://inspect.aisi.org.uk/providers.html#openrouter)
- [OpenRouter model registry](https://openrouter.ai/docs/guides/overview/models)

Developer country refers to the developer's home base. The model catalogue records the OpenRouter author namespace; `qwen` maps to Alibaba Cloud and `z-ai` to Z.ai. Country references: [OpenAI](https://openai.com/careers/strategic-finance-generalist-san-francisco/), [Anthropic](https://d18rn0p25nwr6d.cloudfront.net/CIK-0002130357/93546a92-2303-471b-905d-9a9356fae905.pdf), [Alibaba Cloud](https://www.alibabacloud.com/en/global-offices), and [Z.ai](https://www1.hkexnews.hk/listedco/listconews/sehk/2026/1029/2026102901811.pdf).
