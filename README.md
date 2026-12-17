# Self-Hosted AI Coding Agent Benchmark

**Can a self-hosted AI coding agent solve real GitHub issues without relying on a commercial LLM API?**

I tested **Qwen3.6-35B-A3B-FP8 with mini-SWE-agent** on 10 issues from SWE-bench Verified, covering five Python repositories.

The agent successfully resolved 4 issues. Three submitted patches failed independent evaluation, while another three runs reached the step limit without submitting a patch.

![Benchmark outcomes](01-benchmark-outcomes.png)

## Results

| Outcome | Issues |
|---|---:|
| Resolved successfully | 4 |
| Patch submitted but not resolved | 3 |
| No patch submitted (step limit reached) | 3 |
| **Total** | **10** |

These results represent a small, controlled experiment, not a general benchmark of the model's coding ability.

## Experiment setup

| Component | Configuration |
|---|---|
| GPU | NVIDIA RTX PRO 6000 Blackwell, 96 GB |
| GPU platform | GPUHub |
| Model | Qwen3.6-35B-A3B-FP8 |
| Inference server | vLLM 0.17.1 |
| Coding agent | mini-SWE-agent |
| Evaluation dataset | SWE-bench Verified |
| Issues | 10 across 5 Python repositories |
| Agent environment | WSL 2 with Docker |
| Context window | 65,536 tokens |
| Step limit | 100 |
| Command timeout | 45 minutes |

I selected two issues per repository using seed 42, excluding the pilot issues.

### Runtime and estimated cost

The agent commands took **57 minutes and 33 seconds combined**.

The complete scored session took approximately **2 hours and 32 minutes**. At the displayed GPU rental rate of **$1.38/hour**, this corresponds to approximately **$3.50**.

This estimate excludes initial setup, pilot runs, overnight idle time, storage, taxes, and local execution costs.

## Repository files

| File | Description |
|---|---|
| [`README.md`](README.md) | Project overview, benchmark results, and limitations |
| [`REPRODUCING.md`](REPRODUCING.md) | Setup and execution notes |
| [`run_benchmark.py`](run_benchmark.py) | Benchmark runner for executing and evaluating selected issues |
| [`selected_issues.json`](selected_issues.json) | The ten selected SWE-bench Verified issues |
| [`qwen-local.yaml`](qwen-local.yaml) | Configuration for connecting mini-SWE-agent to the self-hosted vLLM API |
| [`requirements-lock.txt`](requirements-lock.txt) | Recorded Python dependency versions |
| [`benchmark-results.csv`](benchmark-results.csv) | Per-issue results and recorded benchmark measurements |
| [`01-benchmark-outcomes.png`](01-benchmark-outcomes.png) | Visualization of resolved, failed, and incomplete issues |
| [`02-gpu-telemetry.png`](02-gpu-telemetry.png) | GPU monitoring results from the original experiment |
| [`03-experiment-architecture.png`](03-experiment-architecture.png) | Diagram of the experiment's main components |

## Experiment architecture

![Experiment architecture](03-experiment-architecture.png)

The experiment used a self-hosted language model served through vLLM on a GPUHub GPU instance.

mini-SWE-agent interacted with the model through an OpenAI-compatible API endpoint. Issue execution and evaluation used Docker under WSL 2.

The agent attempted the selected issues and submitted patches for evaluation through the SWE-bench harness.

## GPU telemetry

![GPU telemetry](02-gpu-telemetry.png)

GPU monitoring data was collected during the experiment to help understand resource utilization while serving the model.

## Reproducing the experiment

Start with [REPRODUCING.md](REPRODUCING.md) for environment requirements, model endpoint configuration, benchmark execution, and operational considerations.

The benchmark runner and configurations are included for reference and further experimentation.

**Reproducibility disclosure:** The original experiment environment is no longer available, and the repository's benchmark runner has not been executed end to end since publication. The historical measurements above come from the original experiment, not a newly validated run of the published code.

The runner may require adjustments for different versions of mini-SWE-agent, SWE-bench, Docker, and vLLM.

Executing it can download large Docker images, run generated code in containers, and incur GPU infrastructure costs.

## Limitations

This experiment has several limitations:

- Only ten SWE-bench Verified issues were evaluated.
- The issues came from five Python repositories.
- The model may have encountered some benchmark-related material during training.
- Results may vary with agent configuration, model serving, software versions, and available computational resources.
- The cost estimate reflects the recorded GPU rental session, not a comprehensive deployment or ownership cost.
- The public runner has not yet been independently validated against the original results.

The findings should therefore be interpreted as one small experimental evaluation rather than evidence of a general 40% success rate across software engineering tasks.

## Article

A detailed technical article discussing the experiment, results, and limitations is being prepared for publication.

## Disclosure

I work at GPUHub and used one of its GPU instances for this experiment.
