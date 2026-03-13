#!/usr/bin/env python3
from __future__ import annotations
import argparse, json, re
from pathlib import Path
ROOT = Path(__file__).resolve().parent
DEFAULT_REPO_PATH = ROOT.parent.parent / 'tinyxml2'
DEFAULT_OUTPUT_PATH = ROOT / 'dependency_inventory.json'
def main():
    ap=argparse.ArgumentParser(); sp=ap.add_subparsers(dest='command', required=True); sp.add_parser('install'); rp=sp.add_parser('run'); rp.add_argument('--repo'); rp.add_argument('--output'); a=ap.parse_args()
    if a.command=='install': return 0
    repo=Path(a.repo or DEFAULT_REPO_PATH).resolve(); out=Path(a.output or DEFAULT_OUTPUT_PATH).resolve(); cm=(repo/'CMakeLists.txt').read_text(encoding='utf-8', errors='ignore'); rd=(repo/'README.md').read_text(encoding='utf-8', errors='ignore')
    direct=sorted(set(re.findall(r'find_package\(([^)\s]+)', cm))); embedded=[n for n in ['unity','json-patch-tests','fuzzing'] if (repo/'tests'/n).exists() or (repo/n).exists()]; build_tools=[t for t in ['cmake','gcc','ctest','make'] if t in cm.lower() or t in rd.lower()]
    risk=[]
    if 'git submodule' in rd.lower(): risk.append('submodule usage referenced')
    if embedded: risk.append('vendored test or support components present')
    if not direct: risk.append('no explicit external package declarations in CMakeLists.txt')
    payload={'direct_dependencies':direct,'embedded_components':embedded,'build_tools':build_tools,'risk_flags':risk}
    out.write_text(json.dumps(payload, indent=2), encoding='utf-8'); print(json.dumps(payload, indent=2)); return 0
if __name__=='__main__': raise SystemExit(main())
