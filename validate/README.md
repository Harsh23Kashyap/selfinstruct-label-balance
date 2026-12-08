# validate

`validate_extension.py`: an independent check of results/extension/extension.json. It reimplements the labelling, split, cohort and statistics from the raw files and PROTOCOL.md without importing src/ or the runner, and runs corruption tests. Usage: `environment/.venv/bin/python validate/validate_extension.py <output name>`, which writes results/<output name>.
