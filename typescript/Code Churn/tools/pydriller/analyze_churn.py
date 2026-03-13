#!/usr/bin/env python3

from __future__ import annotations

import json
import sys
from collections import defaultdict
from pathlib import Path

from pydriller import Repository


TARGET_PATH = "packages/zod/src"


def main() -> int:
    repo = Path(sys.argv[1]).resolve()
    output = Path(sys.argv[2]).resolve()
    output.parent.mkdir(parents=True, exist_ok=True)

    stats: dict[str, dict[str, int | str]] = defaultdict(lambda: {"commit_count": 0, "added_lines": 0, "deleted_lines": 0, "total_churn": 0, "last_commit": ""})
    total_commits = 0
    total_modifications = 0

    for commit in Repository(str(repo), filepath=TARGET_PATH).traverse_commits():
        total_commits += 1
        for mod in commit.modified_files:
            path_name = mod.new_path or mod.old_path
            if not path_name:
                continue
            normalized = path_name.replace("\\", "/")
            if not normalized.startswith(TARGET_PATH):
                continue
            total_modifications += 1
            entry = stats[path_name]
            entry["commit_count"] += 1
            entry["added_lines"] += mod.added_lines
            entry["deleted_lines"] += mod.deleted_lines
            entry["total_churn"] += mod.added_lines + mod.deleted_lines
            entry["last_commit"] = commit.hash

    top = sorted(
        (
            {
                "path": path_name,
                "commit_count": int(values["commit_count"]),
                "added_lines": int(values["added_lines"]),
                "deleted_lines": int(values["deleted_lines"]),
                "total_churn": int(values["total_churn"]),
                "last_commit": str(values["last_commit"]),
            }
            for path_name, values in stats.items()
        ),
        key=lambda item: (item["total_churn"], item["commit_count"]),
        reverse=True,
    )[:20]

    result = {
        "repo": str(repo),
        "summary": {
            "total_commits": total_commits,
            "total_files_touched": len(stats),
            "total_file_modifications": total_modifications,
        },
        "top_files": top,
    }
    output.write_text(json.dumps(result, indent=2), encoding="utf-8")
    print(json.dumps(result, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
