#!/usr/bin/env python3
from __future__ import annotations
import argparse, subprocess
from pathlib import Path
ROOT = Path(__file__).resolve().parent
DEFAULT_REPO_PATH = ROOT.parent.parent / 'tinyxml2'
DEFAULT_OUTPUT_PATH = ROOT / 'clang_tidy_report.txt'
CLANG_TIDY = Path('C:/msys64/mingw64/bin/clang-tidy.exe')
def main():
    ap=argparse.ArgumentParser(); sp=ap.add_subparsers(dest='command', required=True); sp.add_parser('install'); rp=sp.add_parser('run'); rp.add_argument('--repo'); rp.add_argument('--output'); rp.add_argument('tool_args', nargs=argparse.REMAINDER); a=ap.parse_args()
    if a.command=='install': return 0 if CLANG_TIDY.is_file() else 1
    repo=Path(a.repo or DEFAULT_REPO_PATH).resolve(); out=Path(a.output or DEFAULT_OUTPUT_PATH).resolve(); args=a.tool_args[1:] if a.tool_args and a.tool_args[0]=='--' else a.tool_args
    cmd=args or [str(repo/'tinyxml2.cpp'),'--checks=-*,clang-analyzer-*,bugprone-*,readability-*','--','-I',str(repo)]
    r=subprocess.run([str(CLANG_TIDY), *cmd], capture_output=True, text=True, cwd=str(repo)); txt=r.stdout+r.stderr; out.write_text(txt, encoding='utf-8'); print(txt, end=''); return r.returncode
if __name__=='__main__': raise SystemExit(main())
