from __future__ import annotations

from pathlib import Path

from _runner_common import ensure_command, ensure_download, load_tool_config, parse_known_runner_args, resolve_repo, run_command, tool_dir


def ck_jar() -> Path:
    config = load_tool_config("ck")
    return ensure_download(config["install"]["url"], tool_dir("ck") / config["install"]["archive_name"])


def main() -> int:
    _, args, tool_args = parse_known_runner_args("Install or run CK metrics for Java repositories.")

    if args.command == "install":
        ck_jar()
        return 0

    ensure_command("java")
    repo = resolve_repo(args.repo)
    default_args = [str(repo), "false", "0", "true"]
    return run_command(["java", "-jar", str(ck_jar()), *(tool_args or default_args)], cwd=repo)


if __name__ == "__main__":
    raise SystemExit(main())
