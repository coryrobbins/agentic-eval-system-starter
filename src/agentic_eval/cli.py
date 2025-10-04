
import argparse, os
from .settings import Settings
from .configs import load_config
from .provider import get_adapter
from .utils import load_jsonl
from .runner import run_experiment
from .report import aggregate, save_scatter
def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--config", required=True)
    ap.add_argument("--n-points", type=int, default=32)
    args=ap.parse_args()
    cfg=load_config(args.config); s=Settings(); adapter=get_adapter(s)
    dataset=load_jsonl(cfg["dataset"])
    df=run_experiment(adapter, dataset, cfg, n_points=args.n_points)
    out_dir=cfg.get("output_dir","outputs"); os.makedirs(out_dir, exist_ok=True)
    raw=f"{out_dir}/raw_runs.csv"; agg_path=f"{out_dir}/agg_sorted.csv"; png=f"{out_dir}/pareto_quality_vs_latency.png"
    df.to_csv(raw, index=False); agg=aggregate(df); agg.sort_values(["robust_quality"], ascending=False).to_csv(agg_path, index=False)
    save_scatter(agg, png); print(f"Saved raw: {raw}\nSaved agg: {agg_path}\nSaved plot: {png}")
if __name__=="__main__": main()
