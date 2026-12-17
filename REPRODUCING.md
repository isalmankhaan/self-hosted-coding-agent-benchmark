# Benchmark runner

The original runs used WSL 2 with Docker, GNU timeout, Python 3.12, mini-SWE-agent and the SWE-bench harness. Keep the files together in the repository root. See requirements-lock.txt for the recorded Python dependencies.

The agent expects a vLLM endpoint at http://127.0.0.1:8000/v1 serving the model as qwen-coder with native tool calling and a 65,536-token context. The value local in qwen-local.yaml is a placeholder for the local endpoint. The runner overrides the YAML default with the scored limit of 100 steps.

From the repository root, use python run_benchmark.py after configuring the environment. It pulls the benchmark Docker images, runs the agent and evaluates submitted patches. It writes data to results/benchmark-10, checks Windows disk space at /mnt/c, stops matching agent test containers after each issue and removes the corresponding Docker image.

The selected issue list comes from the original run. This copy of the runner reads the list from the repository root and creates its output directory. The syntax and selected issue list were checked. The benchmark was not rerun for this release.
