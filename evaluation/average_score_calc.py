import argparse
import json
import os
import re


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


def collect_scores(directory_path, ids):
    all_scores = []
    missing_logs = []

    for idx in ids:
        directory = os.path.join(directory_path, f"example_{idx}")
        log_file_path = os.path.join(directory, "eval_4v_rollback.log")

        if not os.path.exists(log_file_path):
            missing_logs.append(idx)
            all_scores.append({"id": idx})
            continue

        with open(log_file_path, "r", encoding="utf-8") as file:
            log_contents = file.read()

        pattern = r"Evaluating ([^=]+).*?\[FINAL SCORE\]: (\d{1,3})"
        matches = re.findall(pattern, log_contents, re.DOTALL)

        scores = {"id": idx}
        for setting, score in matches:
            scores[setting.strip()] = int(score)

        all_scores.append(scores)

    return all_scores, missing_logs


def calculate_average_scores(all_scores):
    total_scores = {}
    count = {}
    undone_list = []

    for entry in all_scores:
        score_items = [(setting, score) for setting, score in entry.items() if setting != "id"]
        if score_items:
            for setting, score in score_items:
                total_scores.setdefault(setting, 0)
                count.setdefault(setting, 0)
                total_scores[setting] += score
                count[setting] += 1
        else:
            undone_list.append(entry["id"])

    average_scores = {
        setting: total_scores[setting] / count[setting]
        for setting in total_scores
        if count[setting] > 0
    }
    return average_scores, undone_list


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--workspace", type=str, default="./result", help="Directory containing example_<id> eval logs.")
    parser.add_argument("--start", type=int, default=1, help="First benchmark id to include.")
    parser.add_argument("--end", type=int, default=2, help="Last benchmark id to include.")
    parser.add_argument("--ids", type=str, default=None, help="Comma/range ids, for example: 1,3,5-8.")
    args = parser.parse_args()

    ids = parse_ids(args.ids) or list(range(args.start, args.end + 1))
    all_scores, missing_logs = collect_scores(args.workspace, ids)

    output_path = os.path.join(args.workspace, "automatic_eval_rollback.json")
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(all_scores, f, indent=4, ensure_ascii=False)

    average_scores, undone_list = calculate_average_scores(all_scores)

    print("average scores:")
    print(average_scores)
    if undone_list:
        print(f"unfinished or missing score ids: {undone_list}")
    if missing_logs:
        print(f"missing eval logs: {missing_logs}")
    print(f"score json saved to: {output_path}")


if __name__ == "__main__":
    main()
