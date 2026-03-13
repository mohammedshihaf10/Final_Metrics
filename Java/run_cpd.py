from __future__ import annotations

from pathlib import Path

from _runner_common import ensure_command, ensure_download, load_tool_config, parse_known_runner_args, resolve_repo, run_command, tool_dir


def cpd_binary() -> Path:
    config = load_tool_config("cpd")
    archive = ensure_download(config["install"]["url"], tool_dir("cpd") / config["install"]["archive_name"])
    return archive


def main() -> int:
    _, args, tool_args = parse_known_runner_args("Install or run CPD for Java repositories.")

    if args.command == "install":
        cpd_binary()
        return 0

    ensure_command("java")
    repo = resolve_repo(args.repo)
    archive = cpd_binary()
    return run_command(["java", "-cp", str(archive), "net.sourceforge.pmd.cpd.CPD", *tool_args], cwd=repo)


if __name__ == "__main__":
    raise SystemExit(main())
