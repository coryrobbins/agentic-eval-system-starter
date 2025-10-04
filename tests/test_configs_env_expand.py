# tests/test_configs_env_expand.py
from __future__ import annotations

import textwrap
from pathlib import Path

import yaml

from agentic_eval.configs import expand_env_vars, load_config


def test_expand_env_vars_string_with_default(monkeypatch):
    monkeypatch.delenv("FOO", raising=False)
    s = "${FOO:bar}"
    out = expand_env_vars(s)
    assert out == "bar"

    monkeypatch.setenv("FOO", "baz")
    out2 = expand_env_vars(s)
    assert out2 == "baz"


def test_expand_env_vars_nested(monkeypatch):
    monkeypatch.setenv("OUTDIR", "outputs")
    cfg = {
        "a": "${OUTDIR}",
        "b": ["x", "${MISSING:df}"],
        "c": {"inner": "${OUTDIR}", "fallback": "${NOT_SET:ok}"},
    }
    out = expand_env_vars(cfg)
    assert out["a"] == "outputs"
    assert out["b"][1] == "df"
    assert out["c"]["inner"] == "outputs"
    assert out["c"]["fallback"] == "ok"


def test_load_config_expands_env_vars(tmp_path: Path, monkeypatch):
    monkeypatch.setenv("MY_DIR", "custom_out")

    yaml_text = textwrap.dedent(
        """
        output_dir: ${MY_DIR:outputs}
        params:
          temperature: [0.05, 1.5]
        """
    )
    p = tmp_path / "cfg.yaml"
    p.write_text(yaml_text, encoding="utf-8")

    cfg = load_config(str(p))
    assert cfg["output_dir"] == "custom_out"
    assert cfg["params"]["temperature"] == [0.05, 1.5]

