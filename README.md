# from ~/Projects/agentic-eval-starter
cat > README.md <<'MD'
# agentic-eval-system-starter

[![Build](https://github.com/coryrobbins/agentic-eval-system-starter/actions/workflows/ci.yml/badge.svg)](https://github.com/coryrobbins/agentic-eval-system-starter/actions/workflows/ci.yml)

A provider-agnostic starter for **LLM evaluation with Design of Experiments (DOE)**.  
- Decoding sweep over `temperature`, `top_p`, `top_k`, `typical_p`, repetition/presence/frequency penalties, `max_new_tokens`
- **Sobol / Halton** samplers, **noise factors** (seeds, batch size, etc.), robust aggregation
- Pluggable adapters: **local**, **OpenAI**, **Hugging Face**, stubs for **AWS Bedrock** / **GCP Vertex**
- YAML config with **\${ENV:default}** expansion; unit tests included
- Pareto visualization (quality vs latency) + CSV outputs
- Minimal CI workflow (pytest + tiny DOE demo + artifacts)

---

## Flow

```mermaid
flowchart LR
  A[CLI: agentic_eval.cli] --> B[Load YAML config]
  B --> C["Env Settings (.env)"]
  C --> D["Select Adapter (local / openai / hf / bedrock / vertex)"]
  B --> E["Load Dataset (JSONL)"]
  B --> F["DOE Sampler (Sobol / Halton)"]
  D --> G["Loop: configs × noise × seeds × prompts"]
  E --> G
  F --> G
  G --> H["adapter.generate(...)"]
  H --> I["Compute Metrics (quality, distinct-n, repetition, latency, tokens)"]
  I --> J["Aggregate (mean / std / robust)"]
  J --> K["Pareto Plot (quality vs latency)"]
  K --> L["Write outputs/ (CSV + PNG)"]
```

---

## **Quickstart**

`python -m venv .venv`
`source .venv/bin/activate`
`pip install -e .                      # base install (no torch)`
`# Optional extras:`
`# pip install -e ".[doe]"             # SciPy for Sobol`
`# pip install -e ".[hf]"              # Transformers + torch (Python 3.11 recommended)`

`cp .env.example .env`
`export $(grep -v '^#' .env | xargs)`
`python -m agentic_eval.cli --config configs/defaults.yaml --n-points 32`

Outputs:

* `outputs/raw_runs.csv`
* `outputs/agg_sorted.csv`
* `outputs/pareto_quality_vs_latency.png`


## 🔐 Security & Environment

- All secrets live in `.env` (ignored by Git).  
- Never commit API keys; use `${ENV:default}` placeholders in YAML.  
- For CI, add secrets in **Settings → Secrets and variables → Actions**.  
- Local run example:
  ```bash
  source .venv/bin/activate
  export $(grep -v '^#' .env | xargs)
  python -m agentic_eval.cli --config configs/defaults.yaml --n-points 32
  
  # run a DOE sweep, produce CSVs + Pareto image
  make run

  # build the compact HTML report
  make report    # uses: scripts/make_report.py --compact

  # open it (macOS)
  open outputs/report.html  


  Run it
  
  make run
  # compact mode on by default via --compact flag in your Makefile (you can add it)
  report:
  python scripts/make_report.py --out outputs --top-n 12 --compact
  open outputs/report.html```

If you want a “wide/advanced” mode, run without --compact to include all decode columns.

