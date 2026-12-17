# Benchmark runner

The original experiment used WSL 2 with Docker, GNU timeout, Python 3.12, mini-SWE-agent, and the SWE-bench evaluation harness.

Keep the project files together in the repository root. See `requirements-lock.txt` for the recorded Python dependencies.

## Inference setup

The agent expects a vLLM endpoint at `http://127.0.0.1:8000/v1`, serving the model as `qwen-coder` with native tool calling and a 65,536-token context.

The value `local` in `qwen-local.yaml` is a placeholder. Configure the endpoint so it is reachable from the machine running the agent. If vLLM runs on a separate GPU server, its address and network access must be configured accordingly.

The benchmark runner overrides the YAML default with a limit of 100 agent steps.

## Running the benchmark

After configuring the environment, run the following command from the repository root:

```bash
python run_benchmark.py
```

The script downloads the required benchmark Docker images, runs the coding agent on the selected issues, evaluates submitted patches, and writes output to `results/benchmark-10/`.

Before each issue, it checks available disk space. On WSL, it checks `/mnt/c` when available; otherwise, it checks the filesystem containing the current working directory.

The runner does not automatically remove Docker containers or images. Users should inspect and clean up benchmark resources manually after execution. Docker images can consume substantial disk space.

## Reproducibility notes

The selected issue list comes from the original experiment and is stored in `selected_issues.json`.

This repository contains a reconstructed benchmark runner. Its syntax and selected issue list were checked, but the complete benchmark has not been rerun for this release.

The historical results reported in the README come from the original experiment. Running this script may produce different results.

**Important:** This script can download large Docker images, execute generated code inside benchmark containers, and incur GPU inference costs. Review the configuration and run it only in an appropriately isolated environment.
