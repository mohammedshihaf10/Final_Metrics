#!/usr/bin/env python3
from __future__ import annotations
import argparse, json, os, shutil, subprocess
from pathlib import Path
ROOT = Path(__file__).resolve().parent
DEFAULT_REPO_PATH = ROOT.parent.parent / 'cJSON'
DEFAULT_OUTPUT_PATH = ROOT / 'mutation_summary.json'
BUILD_DIR = ROOT / 'mutation_build'
CM = Path(r'C:\Program Files\CMake\bin\cmake.exe')
CTEST = Path(r'C:\Program Files\CMake\bin\ctest.exe')
GCC_DIR = Path(r'C:\msys64\mingw64\bin')
USR_DIR = Path(r'C:\msys64\usr\bin')
def envv():
    e = dict(os.environ)
    e['PATH'] = str(GCC_DIR) + os.pathsep + str(USR_DIR) + os.pathsep + e.get('PATH', '')
    return e
def baseline(repo):
    if BUILD_DIR.exists(): shutil.rmtree(BUILD_DIR)
    e = envv()
    subprocess.run([str(CM), '-G', 'MinGW Makefiles', '-S', str(repo), '-B', str(BUILD_DIR), '-DENABLE_CJSON_TEST=On', '-DENABLE_CUSTOM_COMPILER_FLAGS=Off'], check=True, env=e, cwd=str(ROOT))
    subprocess.run([str(CM), '--build', str(BUILD_DIR)], check=True, env=e, cwd=str(ROOT))
    return subprocess.run([str(CTEST), '--test-dir', str(BUILD_DIR), '--output-on-failure'], env=e, cwd=str(ROOT)).returncode == 0
def mutate(txt):
    for old, new in [(' == ', ' != '), (' != ', ' == '), (' <= ', ' < '), (' >= ', ' > '), (' + ', ' - ')]:
        if old in txt: return txt.replace(old, new, 1), f'replace {old.strip()} with {new.strip()}'
    return None
def main():
    ap=argparse.ArgumentParser(); sp=ap.add_subparsers(dest='command', required=True); sp.add_parser('install'); rp=sp.add_parser('run'); rp.add_argument('--repo'); rp.add_argument('--output'); a=ap.parse_args()
    if a.command=='install': return 0 if CM.is_file() and CTEST.is_file() and (GCC_DIR / 'gcc.exe').is_file() else 1
    repo=Path(a.repo or DEFAULT_REPO_PATH).resolve(); out=Path(a.output or DEFAULT_OUTPUT_PATH).resolve(); src=repo / 'cJSON.c'; orig=src.read_text(encoding='utf-8', errors='ignore'); m = mutate(orig)
    if not m:
        payload = {'tested_mutants': 0, 'killed_mutants': 0, 'survived_mutants': 0, 'mutation_score': 0.0, 'notes': ['no compatible mutation site found']}
    else:
        txt, desc = m; killed = 0; survived = 0
        if baseline(repo):
            try:
                src.write_text(txt, encoding='utf-8')
                killed = 1 if not baseline(repo) else 0
                survived = 0 if killed else 1
            finally:
                src.write_text(orig, encoding='utf-8')
        payload = {'tested_mutants': 1, 'killed_mutants': killed, 'survived_mutants': survived, 'mutation_score': float(killed * 100), 'mutation_description': desc}
    out.write_text(json.dumps(payload, indent=2), encoding='utf-8')
    print(json.dumps(payload, indent=2))
    return 0
if __name__=='__main__': raise SystemExit(main())
