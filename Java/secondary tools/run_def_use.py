from __future__ import annotations

from _runner_common import parse_known_runner_args


def main() -> int:
    _, args, _ = parse_known_runner_args("Install or run definition-use coverage approximation for Java.")
    message = (
        "The local Python-oriented def_use tool bundle was removed. "
        "The notebook and runner were kept, but this runner no longer has an underlying bundled tool to execute."
    )

    if args.command == "install":
        raise SystemExit(message)

    raise SystemExit(message)


if __name__ == "__main__":
    raise SystemExit(main())
