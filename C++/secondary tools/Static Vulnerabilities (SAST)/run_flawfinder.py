#!/usr/bin/env python3
from __future__ import annotations
import argparse, json, re
from pathlib import Path
ROOT = Path(__file__).resolve().parent
DEFAULT_REPO_PATH = ROOT.parent.parent / 'tinyxml2'
DEFAULT_OUTPUT_PATH = ROOT / 'flawfinder_report.txt'
PATTERNS = {
    'unsafe-copy': r'(strcpy|strcat|sprintf|vsprintf|gets)',
    'unsafe-memory': r'(memcpy|memmove|memset)',
    'unsafe-scan': r'(sscanf|fscanf|scanf)',
    'tmp-or-rand': r'(tmpnam|rand|srand)',
}
def main():
    ap=argparse.ArgumentParser(); sp=ap.add_subparsers(dest='command', required=True); sp.add_parser('install'); rp=sp.add_parser('run'); rp.add_argument('--repo'); rp.add_argument('--output'); a=ap.parse_args()
    if a.command=='install': return 0
    repo=Path(a.repo or DEFAULT_REPO_PATH).resolve(); out=Path(a.output or DEFAULT_OUTPUT_PATH).resolve(); hits=[]
    files = (
        list(repo.glob('*.cpp'))
        + list(repo.glob('*.cc'))
        + list(repo.glob('*.cxx'))
        + list(repo.glob('*.h'))
        + list(repo.glob('*.hpp'))
        + list((repo/'test').rglob('*.cpp'))
        + list((repo/'test').rglob('*.h'))
    )
    for path in files:
        lines=path.read_text(encoding='utf-8', errors='ignore').splitlines()
        for i,line in enumerate(lines,1):
            for rule,pat in PATTERNS.items():
                if re.search(pat, line):
                    hits.append({'check_id':rule,'path':str(path.relative_to(repo)),'line':i,'message':line.strip()[:200]})
    payload={'tool':'security-pattern-scan','findings':len(hits),'results':hits[:200]}
    out.write_text(json.dumps(payload, indent=2), encoding='utf-8'); print(json.dumps(payload, indent=2)); return 0
if __name__=='__main__': raise SystemExit(main())
