run:
	python -m agentic_eval.cli --config configs/defaults.yaml --n-points 32

report:
	python scripts/make_report.py --out outputs --top-n 12

test:
	pytest -q

clean:
	rm -rf outputs

