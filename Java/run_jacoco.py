from __future__ import annotations

from pathlib import Path

from _runner_common import ensure_command, ensure_download, load_tool_config, parse_known_runner_args, resolve_repo, run_command, tool_dir


def jacoco_cli_jar() -> Path:
    config = load_tool_config("jacoco")
    return ensure_download(config["install"]["url"], tool_dir("jacoco") / config["install"]["archive_name"])


def main() -> int:
    _, args, tool_args = parse_known_runner_args("Install or run JaCoCo CLI for Java repositories.")

    if args.command == "install":
        jacoco_cli_jar()
        return 0

    ensure_command("java")
    repo = resolve_repo(args.repo)
    return run_command(["java", "-jar", str(jacoco_cli_jar()), *tool_args], cwd=repo)


if __name__ == "__main__":
    raise SystemExit(main())
