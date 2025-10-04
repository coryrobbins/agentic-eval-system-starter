
from typing import List, Dict, Any
import pandas as pd
from .samplers import sobol_or_halton
from .configs import map_unit_to_params
from .metrics import compute_metrics
def run_experiment(adapter, dataset: List[Dict[str, Any]], cfg: Dict[str, Any], n_points: int = 32):
    bounds=cfg["params"]; noise_grid=cfg.get("noise",[{"batch_size":1}]); seeds=cfg.get("seeds",[13,37,101])
    reps=int(cfg.get("reps_per_prompt",1))
    d=len(bounds.keys()); X=sobol_or_halton(n_points,d,True)
    decode_cfgs=[map_unit_to_params(list(x), bounds) for x in X]
    rows=[]
    for cfg_idx, decode in enumerate(decode_cfgs):
        for noise in noise_grid:
            for seed in seeds:
                for sample in dataset:
                    for _ in range(reps):
                        out=adapter.generate(sample, decode, noise, seed=seed)
                        mets=compute_metrics(sample, out)
                        rows.append({"cfg_idx":cfg_idx, **{f"decode.{k}":v for k,v in decode.items()},
                                     **{f"noise.{k}":v for k,v in noise.items()}, "seed":seed,
                                     "sample_id":sample.get("id"), "task":sample.get("task"), **mets})
    return pd.DataFrame(rows)
