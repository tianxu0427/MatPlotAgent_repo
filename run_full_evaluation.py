import argparse
import json
import os
import subprocess
import sys


def parse_ids(ids_text):
    if not ids_text:
        return None
    ids = []
    for part in ids_text.split(","):
        part = part.strip()
        if not part:
            continue
        if "-" in part:
            start, end = part.split("-", 1)
            ids.extend(range(int(start), int(end) + 1))
        else:
            ids.append(int(part))
    return ids


def get_benchmark_count(repo_root):
    benchmark_path = os.path.join(repo_root, "benchmark_data", "benchmark_instructions.json")
    with open(benchmark_path, "r", encoding="utf-8") as file:
        return len(json.load(file))


def run_command(command, repo_root):
    print("Running:", " ".join(command), flush=True)
    subprocess.run(command, cwd=repo_root, check=True)


def main():
    parser = argparse.ArgumentParser(description="Run MatPlotAgent generation, evaluation, and score aggregation.")
    parser.add_argument("--workspace", type=str, default="./result", help="Directory used for generated outputs and eval logs.")
    parser.add_argument("--start", type=int, default=1, help="First benchmark id to run.")
    parser.add_argument("--end", type=int, default=None, help="Last benchmark id to run. Defaults to the full benchmark.")
    parser.add_argument("--ids", type=str, default=None, help="Comma/range ids, for example: 1,3,5-8.")
    parser.add_argument("--visual_refine", choices=["true", "false"], default="true")
    parser.add_argument("--skip_generation", action="store_true", help="Only run API eval and average score aggregation.")
    parser.add_argument("--skip_eval", action="store_true", help="Only run generation and average score aggregation.")
    parser.add_argument("--rerun_existing", action="store_true", help="Regenerate examples even if their folders already exist.")
    args = parser.parse_args()

    repo_root = os.path.dirname(os.path.abspath(__file__))
    end = args.end or get_benchmark_count(repo_root)
    ids = parse_ids(args.ids) or list(range(args.start, end + 1))
    ids_arg = args.ids or f"{args.start}-{end}"

    os.makedirs(os.path.join(repo_root, args.workspace), exist_ok=True)

    if not args.skip_generation:
        workflow_command = [
            sys.executable,
            "workflow.py",
            "--workspace",
            args.workspace,
            "--ids",
            ids_arg,
            "--visual_refine",
            args.visual_refine,
        ]
        if args.rerun_existing:
            workflow_command.extend(["--rerun_existing", "true"])
        run_command(workflow_command, repo_root)

    if not args.skip_eval:
        for idx in ids:
            run_command(
                [
                    sys.executable,
                    "evaluation/api_eval.py",
                    str(idx),
                    "--workspace",
                    args.workspace,
                ],
                repo_root,
            )

    average_command = [
        sys.executable,
        "evaluation/average_score_calc.py",
        "--workspace",
        args.workspace,
        "--ids",
        ids_arg,
    ]
    run_command(average_command, repo_root)


if __name__ == "__main__":
    main()
