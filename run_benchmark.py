import json
import re
import shutil
import subprocess
import time
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path("results/benchmark-10")
DATASET = "SWE-bench/SWE-bench_Verified"

issues = json.loads(
    (Path(__file__).resolve().parent / "selected_issues.json").read_text()
)


def read_evaluation_result(run_id, issue):
    """Read the SWE-bench per-instance evaluation report."""
    paths = [
        Path("logs/evaluation") / run_id,
        Path("logs/run_evaluation") / run_id,
    ]

    matches = []
    for base in paths:
        if base.exists():
            matches.extend(base.glob(f"*/{issue}/report.json"))

    if len(matches) != 1:
        raise RuntimeError(
            f"Expected one evaluation report for {issue}, "
            f"found {len(matches)}. Check the evaluation logs."
        )

    report = json.loads(matches[0].read_text())

    if issue not in report or not isinstance(
        report[issue].get("resolved"), bool
    ):
        raise RuntimeError(
            f"Invalid evaluation result for {issue}: "
            f"{matches[0]}"
        )

    return report[issue]["resolved"]


def now():
    return datetime.now(timezone.utc).isoformat()

def run(command, logfile):
    with logfile.open("a") as log:
        process = subprocess.Popen(
            command,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True
        )

        for line in process.stdout:
            print(line, end="", flush=True)
            log.write(line)
            log.flush()

        return process.wait()

ROOT.mkdir(parents=True, exist_ok=True)

for number, item in enumerate(issues, 1):
    issue = item["instance_id"]
    image = item["image"]
    folder = ROOT / issue
    folder.mkdir(exist_ok=True)

    summary_file = folder / "summary.json"

    if summary_file.exists():
        print(f"Skipping recorded issue: {issue}")
        continue

    print(f"\n{'=' * 70}")
    print(f"ISSUE {number}/{len(issues)}: {issue}")
    print(f"{'=' * 70}")

    
    disk_path = Path("/mnt/c") if Path("/mnt/c").exists() else Path.cwd()
    free_gb = shutil.disk_usage(disk_path).free / 1024**3


    if free_gb < 2:
        print(f"Less than 2 GiB free on {disk_path}.")
        print("Benchmark paused to protect available disk space.")
        break

    result = {
        "instance_id": issue,
        "repo": item["repo"],
        "difficulty": item["difficulty"],
        "image": image,
        "started_at": now()
    }

    start = time.monotonic()
    pull_code = 1

    for attempt in range(2):
        pull_code = run(
            ["docker", "pull", image],
            folder / "docker-pull.log"
        )
        if pull_code == 0:
            break

    result["image_pull_seconds"] = round(
        time.monotonic() - start, 2
    )

    if pull_code != 0:
        result["status"] = "image_pull_failed"
        summary_file.write_text(json.dumps(result, indent=2))
        continue

    result["agent_started_at"] = now()
    start = time.monotonic()

    agent_code = run([
        "timeout", "--kill-after=30s", "45m",
        "mini-extra", "swebench",
        "--subset", DATASET,
        "--split", "test",
        "--filter", f"^{re.escape(issue)}$",
        "--workers", "1",
        "--environment-class", "docker",
        "-c", "swebench.yaml",
        "-c", "qwen-local.yaml",
        "-c", "agent.step_limit=100",
        "--output", str(folder)
    ], folder / "agent.log")

    result["agent_seconds"] = round(
        time.monotonic() - start, 2
    )
    result["agent_finished_at"] = now()
    result["agent_exit_code"] = agent_code
    result["api_calls"] = 0
    result["input_tokens"] = 0
    result["output_tokens"] = 0

    trajectory = folder / issue / f"{issue}.traj.json"

    if trajectory.exists():
        data = json.loads(trajectory.read_text())

        for msg in data.get("messages", []):
            usage = (
                msg.get("extra", {})
                .get("response", {})
                .get("usage")
            )

            if usage:
                result["api_calls"] += 1
                result["input_tokens"] += usage.get(
                    "prompt_tokens", 0
                )
                result["output_tokens"] += usage.get(
                    "completion_tokens", 0
                )

        for msg in reversed(data.get("messages", [])):
            if msg.get("role") == "exit":
                result["agent_status"] = (
                    msg.get("extra", {})
                    .get("exit_status")
                )
                break

    result["total_tokens"] = (
        result["input_tokens"] + result["output_tokens"]
    )

    preds = folder / "preds.json"
    patch = ""

    if preds.exists():
        predictions = json.loads(preds.read_text())
        patch = predictions.get(issue, {}).get("model_patch") or ""

    result["patch_size"] = len(patch)
    result["resolved"] = False

    if patch:
        start = time.monotonic()

        eval_code = run([
            "python", "-m", "swebench.harness.run_evaluation",
            "--dataset_name", DATASET,
            "--split", "test",
            "--instance_ids", issue,
            "--predictions_path", str(preds),
            "--max_workers", "1",
            "--run_id", f"benchmark-10-{issue}"
        ], folder / "evaluation.log")

        result["evaluation_seconds"] = round(
            time.monotonic() - start, 2
        )
        result["evaluation_exit_code"] = eval_code


    if eval_code == 0:
        result["resolved"] = read_evaluation_result(
            f"benchmark-10-{issue}", issue
        )
    else:
        result["resolved"] = False
        result["evaluation_error"] = (
            "Evaluation process exited with an error."
        )


        result["status"] = (
            "resolved" if result["resolved"]
            else "evaluation_not_resolved"
        )

    else:
        result["status"] = "empty_patch"

    result["finished_at"] = now()

    summary_file.write_text(
        json.dumps(result, indent=2)
    )

    print("\nISSUE SUMMARY:")
    print(json.dumps(result, indent=2))

    containers = subprocess.check_output(
        [
            "docker", "ps", "-aq",
            "--filter", f"ancestor={image}",
            "--filter", "name=minisweagent-"
        ],
        text=True
    ).split()

    for container in containers:
        run(
            ["docker", "stop", container],
            folder / "docker-cleanup.log"
        )

    # Remove only this benchmark's completed Docker image.
    run(
        ["docker", "rmi", image],
        folder / "docker-cleanup.log"
    )

print("\nBENCHMARK EXECUTION FINISHED")
