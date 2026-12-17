# Self-Hosted Coding Agent Benchmark

I tested Qwen3.6-35B-A3B-FP8 with mini-SWE-agent on ten SWE-bench Verified issues from five Python repositories. Four patches passed independent evaluation, three submitted patches failed evaluation, and three runs reached the step limit without submitting a patch.

Inference ran on a single RTX PRO 6000 Blackwell 96 GB instance at GPUHub via vLLM 0.17.1. Repository commands and evaluation ran in Docker under WSL 2. The scored runs used a 65,536-token context, a 100-step limit, and a 45-minute command timeout. I selected two issues per repository using seed 42 and excluded the pilot issues.

The agent commands took 57m 33s combined. The full scored session took approximately 2h 32m, equivalent to $3.50 in GPU rental at the displayed $1.38/hour rate. That estimate excludes initial setup, pilots, overnight idle time, storage, taxes, and local execution costs.

![Outcomes for the ten issues](01-benchmark-outcomes.png)

## Files

- [How to reproduce the benchmark](REPRODUCING.md)
- [Per-issue results and telemetry summary](benchmark-results.csv)
- [Experiment architecture](03-experiment-architecture.png)
- [GPU telemetry during the benchmark](02-gpu-telemetry.png)

This was a ten-issue sample from a public benchmark. The model may have seen some issue material during training.

I work at GPUHub and used one of our instances for this experiment.
