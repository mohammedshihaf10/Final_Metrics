#!/usr/bin/env python3

from __future__ import annotations

import json
import sys
from collections import defaultdict
from pathlib import Path

from pydriller import Repository


def main() -> int:
    repo = Path(sys.argv[1]).resolve()
    output = Path(sys.argv[2]).resolve()
    output.parent.mkdir(parents=True, exist_ok=True)

    churn = defaultdict(lambda: {"commit_count": 0, "added_lines": 0, "deleted_lines": 0, "total_churn": 0})
    total_commits = 0
    total_modifications = 0
    touched = set()

    for commit in Repository(str(repo)).traverse_commits():
        total_commits += 1
        for mod in commit.modified_files:
            path = mod.new_path or mod.old_path
            if not path:
                continue
            touched.add(path)
            total_modifications += 1
            info = churn[path]
            info["commit_count"] += 1
            info["added_lines"] += mod.added_lines
            info["deleted_lines"] += mod.deleted_lines
            info["total_churn"] += mod.added_lines + mod.deleted_lines
            info["last_commit"] = commit.hash

    top_files = sorted(
        [{"path": path, **data} for path, data in churn.items()],
        key=lambda item: (item["total_churn"], item["commit_count"]),
        reverse=True,
    )[:20]

    summary = {
        "repo": str(repo),
        "summary": {
            "total_commits": total_commits,
            "total_files_touched": len(touched),
            "total_file_modifications": total_modifications,
        },
        "top_files": top_files,
    }
    output.write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(json.dumps(summary, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
