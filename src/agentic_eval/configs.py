from __future__ import annotations

import os
import re
from typing import Any, Dict, List, Tuple

import yaml

# Matches ${VAR} or ${VAR:default}
ENV_PATTERN = re.compile(r"\$\{([^:}]+)(?::([^}]*))?\}")


def expand_env_vars(obj: Any) -> Any:
    """
    Recursively expand strings like ${NAME:default} using the environment.
    - ${NAME} -> os.getenv("NAME", "")
    - ${NAME:default} -> os.getenv("NAME", "default")
    Works inside nested dicts/lists.
    """
    if isinstance(obj, dict):
        return {k: expand_env_vars(v) for k, v in obj.items()}
    if isinstance(obj, list):
        return [expand_env_vars(v) for v in obj]
    if isinstance(obj, str):
        def repl(match: re.Match[str]) -> str:
            key = match.group(1)
            default = match.group(2) or ""
            return os.getenv(key, default)

        return ENV_PATTERN.sub(repl, obj)
    return obj


def load_config(path: str) -> Dict[str, Any]:
    """
    Load YAML config and expand ${VAR:default} placeholders.
    """
    with open(path, "r", encoding="utf-8") as f:
        cfg = yaml.safe_load(f)
    return expand_env_vars(cfg)


def map_unit_to_params(
    x: List[float], bounds: Dict[str, Tuple[float, float]]
) -> Dict[str, Any]:
    """
    Map a unit-cube vector x in [0,1]^d into real decoding params using `bounds`.
    """
    order = list(bounds.keys())
    assert len(x) >= len(order), "unit vector too short for bounds"

    vals: Dict[str, Any] = {}
    for i, name in enumerate(order):
        lo, hi = bounds[name]
        if name in ("top_k", "max_new_tokens"):
            v = int(round(lo + x[i] * (hi - lo)))
        else:
            v = lo + x[i] * (hi - lo)
        vals[name] = v

    # Coherence rule: if top_p is very high, disable top_k (treat as 0/off).
    if "top_p" in vals and vals["top_p"] >= 0.98:
        vals["top_k"] = 0

    return vals
