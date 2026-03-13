#!/usr/bin/env python3
from __future__ import annotations
import argparse, json, os, subprocess
from collections import defaultdict
from pathlib import Path
ROOT = Path(__file__).resolve().parent
DEFAULT_REPO_PATH = ROOT.parent.parent / 'tinyxml2'
DEFAULT_OUTPUT_PATH = ROOT / 'git_churn_report.json'
def safe(repo):
    e = dict(os.environ)
    e['GIT_CONFIG_COUNT'] = '1'
    e['GIT_CONFIG_KEY_0'] = 'safe.directory'
    e['GIT_CONFIG_VALUE_0'] = str(repo)
    return e
def main():
    ap=argparse.ArgumentParser(); sp=ap.add_subparsers(dest='command', required=True); sp.add_parser('install'); rp=sp.add_parser('run'); rp.add_argument('--repo'); rp.add_argument('--output'); a=ap.parse_args()
    if a.command=='install': return 0
    repo=Path(a.repo or DEFAULT_REPO_PATH).resolve(); out=Path(a.output or DEFAULT_OUTPUT_PATH).resolve()
    r=subprocess.run(['git','-C',str(repo),'log','--numstat','--format=commit:%H'],check=True,capture_output=True,text=True,env=safe(repo))
    s=defaultdict(lambda:{'commit_count':0,'added_lines':0,'deleted_lines':0}); commits=0; seen=set()
    for raw in r.stdout.splitlines():
        if raw.startswith('commit:'): commits+=1; seen=set(); continue
        p=raw.split('	')
        if len(p)!=3: continue
        ad,de,path=p; ad=0 if ad=='-' else int(ad); de=0 if de=='-' else int(de); item=s[path]; item['added_lines']+=ad; item['deleted_lines']+=de
        if path not in seen: item['commit_count']+=1; seen.add(path)
    tops=[{'path':k,**v,'total_churn':v['added_lines']+v['deleted_lines']} for k,v in s.items()]; tops.sort(key=lambda x:x['total_churn'], reverse=True)
    payload={'summary':{'total_files_touched':len(s),'total_commits':commits},'top_files':tops[:20]}
    out.write_text(json.dumps(payload, indent=2), encoding='utf-8'); print(json.dumps(payload, indent=2)); return 0
if __name__=='__main__': raise SystemExit(main())
