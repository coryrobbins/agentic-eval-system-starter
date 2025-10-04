# from ~/Projects/agentic-eval-starter
cat > README.md <<'MD'
# agentic-eval-system-starter

[![Build](https://github.com/coryrobbins/agentic-eval-system-starter/actions/workflows/ci.yml/badge.svg)](https://github.com/coryrobbins/agentic-eval-system-starter/actions/workflows/ci.yml)

A provider-agnostic starter for **LLM evaluation with Design of Experiments (DOE)**.  
Supports local mock, OpenAI, Hugging Face Transformers, and stubs for AWS Bedrock / GCP Vertex.  
Includes **Sobol/ Halton** sampling, **noise factors** (e.g., batch size), **robust metrics**, and a **Pareto** plot.

---

## ✨ Features
- DOE sweep over decoding knobs: `temperature`, `top_p`, `top_k`, `typical_p`, repetition/presence/frequency penalties, `max_new_tokens`
- Noise factors (outer array): seeds, batch size, etc.
- Metrics: quality proxy, diversity (`distinct-n`), repetition rate, latency, tokens
- Robust aggregation: `robust_quality = mean − 0.5·std`
- Provider router via `PROVIDER`: `local | openai | hf | bedrock | vertex`
- Config via YAML with **${ENV:default}** interpolation
- CI workflow (pytest + DOE demo + artifacts)

---

## 🧭 Flow (high level)

```mermaid
flowchart LR
  A[CLI: agentic_eval.cli] --> B[Load YAML config]
  B --> C[Env Settings (.env)]
  C --> D[Select Adapter<br/>local/openai/hf/bedrock/vertex]
  B --> E[Load Dataset (JSONL)]
  B --> F[DOE Sampler (Sobol/ Halton)]
  D --> G[Loop: configs × noise × seeds × prompts]
  E --> G
  F --> G
  G --> H[adapter.generate(...)]
  H --> I[Compute Metrics]
  I --> J[Aggregate (mean/std/robust)]
  J --> K[Pareto Plot (quality vs latency)]
  K --> L[Write outputs/ CSV + PNG]

