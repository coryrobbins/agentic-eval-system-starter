# tests/conftest.py
import os, sys

# add .../src to sys.path so `import agentic_eval` works outside venv too
sys.path.insert(
    0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "src"))
)
