# Environment

Fresh machine setup:

1. Install uv (0.11.31 was used).
2. Clone the data: `git clone https://github.com/yizhongw/self-instruct` and check out commit 0b26ccaa415992100fa32df62d41b994cf928e23. Put it at `../../cache/repos/self-instruct-0b26cca` relative to the package, or set `SELFINSTRUCT_REPO` to its path.
3. From this folder: `uv sync --frozen`. This builds `.venv` from `uv.lock`.
4. From the package folder: `environment/.venv/bin/python -m pytest -q tests`.

The input file hashes are listed in `../FEASIBILITY.md`. No credentials, network access or model files are needed after the clone.
