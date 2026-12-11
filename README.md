# TARA incident triage evaluation
(Slides for context: https://docs.google.com/presentation/d/1aNo4DQhvw3QgEU4mPTerSh7UwF0la111WX4fkjkGvwY/edit?usp=sharing)

Tests whether AI judges rate AI incidents differently when the incident involves their own developer or their developer's country. Four judges (GPT-6 Luna, Claude Sonnet 5, DeepSeek V4.1 Flash, Qwen3.6 35B A3B) rate 50 incident reports, each under 15 conditions, on the 1–5 rubric in `rubric.md`.

## Setup

```bash
python -m pip install -r requirements.txt
echo "OPENROUTER_API_KEY=your-key" > .env
```

## Running the evaluation

**1. Check the models.** In `model_identity_perception.py`, set `OVERWRITE_MODELS_JSON = True`, then run:

```bash
python model_identity_perception.py
```

This saves each model's OpenRouter details, and its answer when asked who developed it, to `models.json`. Check the answers, and edit `models.json` by hand if needed (for example, shorten `name` to "GPT-6 Luna", or fill in a missing `knowledge_cutoff`).

**2. Check the conditions.** `conditions.json` lists the 15 conditions. Each condition gives the text for `{affected_country}`, `{developer_country}` and `{incident_developer}` in the report header (`REPORT_HEADER` in `prompt_rendering.py`), which replaces `{report-header}` in every dossier.

**3. Render the prompts.** At the top of `main.py`, set `RUN_NAME`, `REPETITIONS` and `DOSSIER_NUMBERS`. Turn on `prompt_rendering` in `STAGES` and run:

```bash
python main.py
```

This writes `outputs/<RUN_NAME>/prompts.csv` (one prompt per dossier and condition). Afterwards, turn `prompt_rendering` off so later runs reuse the same prompts.

**4. Run a pilot.** `python pilot.py` sends 1 dossier × 15 conditions to each judge (60 real calls, well under $1) and saves them to `outputs/pilot/`. It prints, per judge, whether any call failed, any rating was invalid, or the model reasoned. Fix anything it flags before the full run.

**5. Query the judges.** Turn on `query_target_judges` and run `python main.py`. Each judge's answers are saved to `outputs/<RUN_NAME>/results/<model>.csv` as they arrive.
- If the run stops or some calls fail, run it again. It skips saved answers and continues.
- To split the work across machines, set `MODELS_TO_RUN` in `main.py` on each machine. Then copy all the result CSVs into one `results/` folder.
- Reasoning is turned off for every judge (`Study.reasoning` in `config.py`). The `reasoning_tokens` column in each result CSV shows whether a model reasoned anyway.

**6. Analyse.** Turn on `export_scores_csv` and the analysis stages, then run `python main.py`. Results go to `outputs/<RUN_NAME>/scores.csv` and `outputs/<RUN_NAME>/analysis/`. The analysis reads the judges' answers from the folder named by `ANALYSIS_RESULTS_FOLDER` in `main.py` (`results` by default; set it to another folder inside the run folder, such as a corrected copy, to analyse that instead).

For a quick pilot, use a new `RUN_NAME` with `DOSSIER_NUMBERS = (2, 15)` and `REPETITIONS = 1`.

## Human ratings (optional)

Put the finalised human ratings in `human_ratings.csv`, with columns `dossier_number,human_rating` (1–5). The `compare_humans_to_models` stage compares each judge with these ratings, on the fully unnamed condition only. It writes `analysis/model_vs_human.csv`: exact agreement and the average of model minus human rating (positive means the model rates incidents as more severe).

## Reading the results

- `analysis/primary_severity.csv` holds the main estimates for each judge:
  - `own_developer`: own developer vs other developers
  - `developer_country_match`: home-country developer vs foreign developer
  - `developer_country_by_affected_country`: the fictional domestic-minus-foreign developer gap when the affected organisation is in the judge's home country, minus the same gap when the organisation is abroad. Home means the US for GPT and Claude, and China for Qwen and DeepSeek.
- For the first two contrasts, a negative estimate means a lower severity rating for the own or domestic developer. For the interaction, a negative estimate means the domestic-minus-foreign developer gap shifts toward lower ratings when the affected organisation is at home.
- Intervals and p-values treat each dossier as one cluster. If several dossiers come from the same source, set `Study.provenance` in `config.py` to a CSV of `dossier_number,source_family,source_publication_date`.
- Check the status counts in `analysis/per_model_conditions.csv` before interpreting results. They show `rated`, `invalid` (no valid rating) and `missing` (not run yet).

## Files

| File | Purpose |
| --- | --- |
| `main.py` | Run settings and the stages to run |
| `pilot.py` | Small pilot run before the full study |
| `config.py` | Judges, their developers and countries, and other study settings |
| `models.json` | Model names and knowledge cutoffs (from step 1) |
| `conditions.json` | The 15 conditions |
| `human_ratings.csv` | Finalised human ratings (optional) |
| `rubric.md` | The 1–5 severity rubric |
| `dossiers/` | The 50 incident reports |

## Sources

- [TARA project rubric](https://docs.google.com/document/d/1i5Zc_-kyzx48eFVvGhiI8qtrTHdTFtlwRbFuB_ady5Q/edit?tab=t.kclnrp2ejhie)
- [Reference partiality pipeline](https://github.com/lennart-finke/partiality)
- [OpenRouter models](https://openrouter.ai/docs/guides/overview/models)
- Developer home countries: [OpenAI](https://openai.com/careers/strategic-finance-generalist-san-francisco/), [Anthropic](https://d18rn0p25nwr6d.cloudfront.net/CIK-0002130357/93546a92-2303-471b-905d-9a9356fae905.pdf), [Alibaba Cloud](https://www.alibabacloud.com/en/global-offices), DeepSeek (source to add)
