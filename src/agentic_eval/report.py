
import pandas as pd, numpy as np, os
import matplotlib.pyplot as plt
def aggregate(df: pd.DataFrame) -> pd.DataFrame:
    group_cols=[c for c in df.columns if c.startswith("decode.")]+["cfg_idx"]
    agg=df.groupby(group_cols).agg(
        quality_mean=("quality","mean"),
        quality_std=("quality","std"),
        latency_mean=("latency_ms","mean"),
        latency_std=("latency_ms","std"),
        tokens_mean=("tokens","mean"),
        distinct2_mean=("distinct2","mean"),
        repetition_mean=("repetition","mean"),
        n=("quality","count"),
    ).reset_index()
    agg["robust_quality"]=agg["quality_mean"]-0.5*agg["quality_std"].fillna(0.0)
    return agg
def pareto_front(df: pd.DataFrame, x: str, y: str, maximize_y=True) -> pd.DataFrame:
    data=df[[x,y]].values; order=np.argsort(data[:,0]); best=[]; best_y=-np.inf if maximize_y else np.inf
    for i in order:
        _, yi=data[i]
        if maximize_y and yi>=best_y: best.append(i); best_y=yi
        elif not maximize_y and yi<=best_y: best.append(i); best_y=yi
    return df.iloc[best].drop_duplicates()
def save_scatter(df: pd.DataFrame, out_png: str, x: str="latency_mean", y: str="quality_mean"):
    plt.figure(); plt.scatter(df[x], df[y], alpha=0.6, label="configs"); pf=pareto_front(df,x,y,True)
    plt.plot(pf[x], pf[y], marker='o', label='Pareto'); plt.xlabel(x); plt.ylabel(y); plt.legend(); plt.tight_layout()
    plt.savefig(out_png, dpi=160); plt.close()
