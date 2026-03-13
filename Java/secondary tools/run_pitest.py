from __future__ import annotations

from pathlib import Path

from _runner_common import ensure_command, parse_known_runner_args, resolve_repo, run_command


def main() -> int:
    _, args, tool_args = parse_known_runner_args("Run PIT mutation testing through Maven.")

    if args.command == "install":
        ensure_command("mvn")
        return 0

    ensure_command("mvn")
    repo = resolve_repo(args.repo)
    default_args = ["org.pitest:pitest-maven:mutationCoverage"]
    return run_command(["mvn", *(tool_args or default_args)], cwd=repo)


if __name__ == "__main__":
    raise SystemExit(main())
