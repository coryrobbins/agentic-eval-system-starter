#!/usr/bin/env python3
from __future__ import annotations
from string import Template
import argparse
import base64
import datetime as dt
from io import BytesIO
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd


HTML_TEMPLATE = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8" />
<title>Agentic Eval Report</title>
<meta name="viewport" content="width=device-width, initial-scale=1" />
<style>
  :root {
    --bg: #0b0e14; --fg: #e6e6e6; --muted: #9aa4af; --card: #11151d; --accent: #7aa2f7;
    --ok: #94f7c5; --warn: #f8d37f; --bad: #f77777;
  }
  * { box-sizing: border-box; }
  body { background: var(--bg); color: var(--fg); font-family: Inter, system-ui, -apple-system, Segoe UI, Roboto, Arial, sans-serif; margin: 0; }
  .wrap { max-width: 1200px; margin: 0 auto; padding: 24px; }
  h1, h2 { margin: 0.6rem 0; }
  .meta { color: var(--muted); font-size: 0.95rem; margin-bottom: 1rem; }
  .card { background: var(--card); border: 1px solid #1a1f29; border-radius: 12px; padding: 16px; margin-bottom: 16px; }
  .grid-2 { display: grid; grid-template-columns: 1fr; gap: 16px; }
  @media (min-width: 1000px) { .grid-2 { grid-template-columns: 1fr 1fr; } }
  .scroll-x { overflow-x: auto; -webkit-overflow-scrolling: touch; }
  table { width: 100%; min-width: 760px; border-collapse: collapse; font-size: 0.95rem; }
  th, td { padding: 8px 10px; border-bottom: 1px solid #1c222d; text-align: left; vertical-align: top; white-space: nowrap; }
  th { color: var(--muted); font-weight: 600; }
  .small { color: var(--muted); font-size: 0.9rem; }
  img { max-width: 100%; height: auto; border-radius: 8px; border: 1px solid #1a1f29; display: block; }
  a { color: var(--accent); text-decoration: none; }
  a:hover { text-decoration: underline; }
  .kvs { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 10px; }
  .kv { background: #0e131d; border: 1px solid #1a1f29; border-radius: 10px; padding: 10px; }
  .kv .k { color: var(--muted); font-size: 0.85rem; }
  .kv .v { font-size: 1.05rem; }
</style>
</head>
<body>
<div class="wrap">
  <h1>Agentic Eval Report</h1>
  <div class="meta">Generated: $ts • Output dir: <code>$out_dir</code></div>

  <!-- Full-width table row -->
  <div class="card">
    <h2>Top Configs (by robust_quality)</h2>
    <div class="scroll-x">
      $top_table
    </div>
    <div class="small">robust_quality = quality_mean − 0.5 × quality_std</div>
  </div>

  <!-- Charts grid -->
  <div class="grid-2">
    <div class="card">
      <h2>Pareto: Quality vs Latency</h2>
      $pareto_img
      <div class="small">If missing, run the CLI once to render the Pareto image.</div>
    </div>

    <div class="card">
      <h2>robust_quality distribution</h2>
      $hist_img
    </div>

    <div class="card">
      <h2>Decode knob correlations → robust_quality</h2>
      $corr_img
      <div class="small">Pearson |corr| on aggregated configs.</div>
    </div>

    <div class="card">
      <h2>Latency vs Quality (aggregated configs)</h2>
      $scatter_img
    </div>
  </div>

  <!-- Summary + Artifacts -->
  <div class="grid-2">
    <div class="card">
      <h2>Summary</h2>
      <div class="kvs">
        <div class="kv"><div class="k">Trials</div><div class="v">$n_trials</div></div>
        <div class="kv"><div class="k">Configs</div><div class="v">$n_cfgs</div></div>
        <div class="kv"><div class="k">Tasks</div><div class="v">$tasks</div></div>
        <div class="kv"><div class="k">Seeds</div><div class="v">$seeds</div></div>
      </div>
    </div>

    <div class="card">
      <h2>Artifacts</h2>
      <ul>
        <li><a href="$raw_rel">$raw_name</a></li>
        <li><a href="$agg_rel">$agg_name</a></li>
      </ul>
    </div>
  </div>
</div>
</body>
</html>
"""

# ---------- helpers ----------

def _format_numeric(df: pd.DataFrame, round_digits: int = 4) -> pd.DataFrame:
    """Round all float columns to `round_digits`."""
    df = df.copy()
    for c in df.columns:
        if pd.api.types.is_float_dtype(df[c]):
            df[c] = df[c].round(round_digits)
    return df

def df_to_html_table(df: pd.DataFrame, cols: list[str], max_rows: int = 10) -> str:
    df = df.copy()
    if len(df) > max_rows:
        df = df.head(max_rows)
    df = _format_numeric(df, 4)
    # Render
    hdr = "".join(f"<th>{c}</th>" for c in cols)
    rows = []
    for _, r in df.iterrows():
        row = "".join(f"<td>{r.get(c, '')}</td>" for c in cols)
        rows.append(f"<tr>{row}</tr>")
    return f"<table><thead><tr>{hdr}</tr></thead><tbody>{''.join(rows)}</tbody></table>"

def fig_to_base64_png() -> str:
    buf = BytesIO()
    plt.tight_layout()
    plt.savefig(buf, format="png", dpi=160, bbox_inches="tight")
    plt.close()
    b64 = base64.b64encode(buf.getvalue()).decode("ascii")
    return f"<img alt='chart' src='data:image/png;base64,{b64}' />"

def hist_robust_quality_img(agg: pd.DataFrame) -> str:
    if "robust_quality" not in agg.columns:
        return "<div class='small'>robust_quality not found.</div>"
    plt.figure()
    plt.hist(agg["robust_quality"].dropna(), bins=20)
    plt.xlabel("robust_quality"); plt.ylabel("count"); plt.title("Distribution")
    return fig_to_base64_png()

def corr_importance_img(agg: pd.DataFrame) -> str:
    cols = [c for c in agg.columns if c.startswith("decode.")]
    if not cols or "robust_quality" not in agg.columns:
        return "<div class='small'>Not enough columns for correlation.</div>"
    sub = agg[cols + ["robust_quality"]].dropna()
    if sub.empty:
        return "<div class='small'>No data for correlation.</div>"
    corr_vals = {}
    for c in cols:
        try:
            s = sub[[c, "robust_quality"]].dropna()
            val = 0.0 if s[c].nunique() <= 1 else float(s[c].corr(s["robust_quality"]))
        except Exception:
            val = 0.0
        corr_vals[c] = abs(val)
    order = sorted(corr_vals.items(), key=lambda kv: kv[1], reverse=True)[:12]
    if not order:
        return "<div class='small'>No variable signal detected.</div>"
    labels, vals = zip(*order)
    plt.figure(figsize=(6, 4.5))
    plt.barh(range(len(vals)), vals)
    plt.yticks(range(len(vals)), labels)
    plt.gca().invert_yaxis()
    plt.xlabel("|Pearson corr|"); plt.title("Decode knob importance")
    return fig_to_base64_png()

def scatter_quality_latency_img(agg: pd.DataFrame) -> str:
    need = {"latency_mean", "quality_mean"}
    if not need.issubset(agg.columns):
        return "<div class='small'>latency_mean/quality_mean not found.</div>"
    plt.figure()
    plt.scatter(agg["latency_mean"], agg["quality_mean"], alpha=0.7)
    plt.xlabel("latency_mean (ms)"); plt.ylabel("quality_mean"); plt.title("Configs: quality vs latency")
    return fig_to_base64_png()

def embed_image_b64(path: Path) -> str:
    if not path.exists():
        return "<div class='small'>No image found.</div>"
    b64 = base64.b64encode(path.read_bytes()).decode("ascii")
    return f"<img alt='Pareto' src='data:image/png;base64,{b64}' />"

# ---------- main ----------

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="outputs", help="Outputs directory")
    ap.add_argument("--top-n", type=int, default=10, help="Top N configs to show")
    ap.add_argument("--compact", action="store_true", help="Use compact column set for Top Configs")
    args = ap.parse_args()

    out_dir = Path(args.out)
    raw_path = out_dir / "raw_runs.csv"
    agg_path = out_dir / "agg_sorted.csv"
    pareto_path = out_dir / "pareto_quality_vs_latency.png"
    report_path = out_dir / "report.html"

    if not agg_path.exists():
        raise SystemExit(f"Missing {agg_path}. Run the CLI first.")

    agg = pd.read_csv(agg_path)
    raw = pd.read_csv(raw_path) if raw_path.exists() else None

    # Compact column set for readability
    compact_cols = [
        "cfg_idx",
        "decode.temperature", "decode.top_p", "decode.top_k", "decode.max_new_tokens",
        "decode.repetition_penalty",
        "quality_mean", "quality_std", "latency_mean", "latency_std", "robust_quality",
    ]
    decode_cols_all = [c for c in agg.columns if c.startswith("decode.")]
    metric_cols_all = ["quality_mean", "quality_std", "latency_mean", "latency_std", "robust_quality"]
    full_cols = ["cfg_idx"] + decode_cols_all + metric_cols_all

    cols = [c for c in (compact_cols if args.compact else full_cols) if c in agg.columns]

    top = agg.sort_values("robust_quality", ascending=False)
    top_table = df_to_html_table(top[cols], cols=cols, max_rows=args.top_n)

    n_trials = int(raw.shape[0]) if raw is not None else int(agg["n"].sum() if "n" in agg.columns else 0)
    n_cfgs = agg["cfg_idx"].nunique() if "cfg_idx" in agg.columns else len(agg)
    tasks = ", ".join(sorted(raw["task"].unique())) if (raw is not None and "task" in raw.columns) else "unknown"
    seeds = sorted(raw["seed"].unique()) if (raw is not None and "seed" in raw.columns) else []

    html = Template(HTML_TEMPLATE).safe_substitute(
        ts=dt.datetime.now().strftime("%Y-%m-%d %H:%M"),
        out_dir=str(out_dir),
        top_table=top_table,
        pareto_img=embed_image_b64(pareto_path),
        hist_img=hist_robust_quality_img(agg),
        corr_img=corr_importance_img(agg),
        scatter_img=scatter_quality_latency_img(agg),
        n_trials=n_trials,
        n_cfgs=n_cfgs,
        tasks=tasks,
        seeds=", ".join(map(str, seeds)),
        raw_rel=raw_path.name,
        raw_name=raw_path.name,
        agg_rel=agg_path.name,
        agg_name=agg_path.name,
    )

    report_path.write_text(html, encoding="utf-8")
    print(f"Wrote {report_path}")


if __name__ == "__main__":
    main()
