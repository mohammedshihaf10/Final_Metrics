#!/usr/bin/env python3
from __future__ import annotations
import argparse, json, hashlib
from pathlib import Path
ROOT = Path(__file__).resolve().parent
DEFAULT_REPO_PATH = ROOT.parent.parent / 'tinyxml2'
DEFAULT_OUTPUT_PATH = ROOT / 'copydetect_report.txt'
WINDOW = 5
def norm(line: str) -> str:
    return ' '.join(line.strip().split())
def main():
    ap=argparse.ArgumentParser(); sp=ap.add_subparsers(dest='command', required=True); sp.add_parser('install'); rp=sp.add_parser('run'); rp.add_argument('--repo'); rp.add_argument('--output'); a=ap.parse_args()
    if a.command=='install': return 0
    repo=Path(a.repo or DEFAULT_REPO_PATH).resolve(); out=Path(a.output or DEFAULT_OUTPUT_PATH).resolve(); windows={}
    files=(
        list(repo.glob('*.cpp'))
        + list(repo.glob('*.cc'))
        + list(repo.glob('*.cxx'))
        + list(repo.glob('*.h'))
        + list(repo.glob('*.hpp'))
        + list((repo/'test').rglob('*.cpp'))
        + list((repo/'test').rglob('*.h'))
    )
    for path in files:
        lines=[norm(x) for x in path.read_text(encoding='utf-8', errors='ignore').splitlines()]
        for i in range(0, max(0, len(lines)-WINDOW+1)):
            block='\n'.join(lines[i:i+WINDOW])
            if not block.strip():
                continue
            h=hashlib.sha1(block.encode('utf-8')).hexdigest()
            windows.setdefault(h, {'block':block, 'occurrences':[]})['occurrences'].append({'path':str(path.relative_to(repo)), 'start_line':i+1, 'end_line':i+WINDOW})
    clones=[{'block':v['block'], 'occurrences':v['occurrences']} for v in windows.values() if len(v['occurrences'])>1]
    payload={'tool':'dup-line-scan','files_tested':len(files),'duplicate_blocks':len(clones),'results':clones[:100]}
    out.write_text(json.dumps(payload, indent=2), encoding='utf-8'); print(json.dumps(payload, indent=2)); return 0
if __name__=='__main__': raise SystemExit(main())
