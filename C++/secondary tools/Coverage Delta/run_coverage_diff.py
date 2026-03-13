#!/usr/bin/env python3
from __future__ import annotations
import argparse, json, os, re, subprocess
from pathlib import Path
ROOT = Path(__file__).resolve().parent
DEFAULT_REPO_PATH = ROOT.parent.parent / 'tinyxml2'
DEFAULT_OUTPUT_PATH = ROOT / 'coverage_delta_secondary.json'
PRIMARY_INFO = ROOT.parent.parent / 'Statement Coverage' / 'gcovr_report' / 'statement_coverage.info'

from pathlib import Path
import re

def load_lines(repo, name="tinyxml2.cpp"):
    return (repo / name).read_text(encoding="utf-8", errors="ignore").splitlines()

def funcs(lines):
    out=[]; i=0
    while i < len(lines):
        s=lines[i].strip()
        if '(' not in s or s.startswith('#') or s.endswith(';'):
            i+=1; continue
        sig=s; j=i
        while '{' not in sig and j+1 < len(lines):
            j+=1; sig += ' ' + lines[j].strip()
        m=re.search(r'([A-Za-z_][A-Za-z0-9_]*)\s*\([^;]*\)\s*\{', sig)
        if not m:
            i+=1; continue
        depth=lines[i].count('{')-lines[i].count('}')
        body=[]; k=i+1
        while k < len(lines):
            body.append(lines[k])
            depth += lines[k].count('{')-lines[k].count('}')
            if depth<=0: break
            k+=1
        out.append({'name':m.group(1),'lineno':i+1,'body':body[:-1] if body else []})
        i=max(k,i+1)
    return out

def dec(text):
    return 1 + len(re.findall(r'\bif\b|\bfor\b|\bwhile\b|\bcase\b', text)) + text.count('&&') + text.count('||') + len(re.findall(r'\?[^:]', text))

def cog(body):
    score=0; nest=0
    for raw in body:
        s=raw.strip(); t=sum(1 for p in [r'\bif\b',r'\bfor\b',r'\bwhile\b',r'\bcase\b',r'\?[^:]'] if re.search(p,s))
        score += t + (nest if t else 0) + s.count('&&') + s.count('||')
        nest += raw.count('{') - raw.count('}')
        nest = max(nest, 0)
    return score

def stmt(info):
    cov=set(); alls=set(); cur=None
    for raw in info.read_text(encoding='utf-8', errors='ignore').splitlines():
        if raw.startswith('SF:'): cur=Path(raw[3:].replace('\\','/')).name
        elif raw.startswith('DA:') and cur=='tinyxml2.cpp':
            n,c=raw[3:].split(',',1); n=int(n); alls.add(n)
            if int(c)>0: cov.add(n)
    return {'covered_lines':sorted(cov),'covered_line_count':len(cov),'num_statements':len(alls),'missing_lines':sorted(alls-cov),'percent_covered':0.0 if not alls else round(len(cov)*100/len(alls),2)}

def br(info):
    tot=0; cov=0; cur=None
    for raw in info.read_text(encoding='utf-8', errors='ignore').splitlines():
        if raw.startswith('SF:'): cur=Path(raw[3:].replace('\\','/')).name
        elif raw.startswith('BRDA:') and cur=='tinyxml2.cpp':
            tot += 1
            cov += 0 if raw.rsplit(',',1)[-1].strip() in {'0','-'} else 1
    return {'num_branches':tot,'covered_branches':cov,'missing_branches':tot-cov,'percent_branches_covered':0.0 if not tot else round(cov*100/tot,2)}

def safe(repo):
    e=dict(os.environ); e['GIT_CONFIG_COUNT']='1'; e['GIT_CONFIG_KEY_0']='safe.directory'; e['GIT_CONFIG_VALUE_0']=str(repo); return e
def diff(repo,b,h):
    r=subprocess.run(['git','-C',str(repo),'diff','--unified=0',b,h],check=True,capture_output=True,text=True,env=safe(repo)); cur=None; ch={}; rx=re.compile(r'^@@ -\d+(?:,\d+)? \+(\d+)(?:,(\d+))? @@')
    for line in r.stdout.splitlines():
        if line.startswith('+++ b/'): cur=Path(line[6:]).name; ch.setdefault(cur,set()); continue
        m=rx.match(line)
        if cur is None or not m: continue
        s=int(m.group(1)); c=int(m.group(2) or '1')
        if c==0: continue
        for v in range(s, s+c): ch[cur].add(v)
    return ch
def main():
    ap=argparse.ArgumentParser(); sp=ap.add_subparsers(dest='command', required=True); sp.add_parser('install'); rp=sp.add_parser('run'); rp.add_argument('--repo'); rp.add_argument('--output'); rp.add_argument('--base-ref', default='HEAD~1'); rp.add_argument('--head-ref', default='HEAD'); a=ap.parse_args()
    if a.command=='install': return 0 if PRIMARY_INFO.is_file() else 1
    repo=Path(a.repo or DEFAULT_REPO_PATH).resolve(); out=Path(a.output or DEFAULT_OUTPUT_PATH).resolve(); cov=set(stmt(PRIMARY_INFO)['covered_lines']); files=[]; tot=0; covtot=0
    for name, lines in sorted(diff(repo, a.base_ref, a.head_ref).items()):
        cover=sorted(lines & cov) if name=='tinyxml2.cpp' else []; files.append({'path':name,'changed_lines':sorted(lines),'covered_changed_lines':cover,'changed_line_count':len(lines),'covered_changed_line_count':len(cover)}); tot += len(lines); covtot += len(cover)
    payload={'base_ref':a.base_ref,'head_ref':a.head_ref,'changed_lines':tot,'covered_changed_lines':covtot,'uncovered_changed_lines':tot-covtot,'diff_coverage_percent':100.0 if tot==0 else round(covtot*100/tot,2),'files':files}
    out.write_text(json.dumps(payload, indent=2), encoding='utf-8'); print(json.dumps(payload, indent=2)); return 0
if __name__=='__main__': raise SystemExit(main())
