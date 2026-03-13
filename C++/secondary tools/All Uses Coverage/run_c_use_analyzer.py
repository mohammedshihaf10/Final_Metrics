#!/usr/bin/env python3
from __future__ import annotations
import argparse, json, re
from pathlib import Path
ROOT = Path(__file__).resolve().parent
DEFAULT_REPO_PATH = ROOT.parent.parent / 'tinyxml2'
DEFAULT_OUTPUT_PATH = ROOT / 'all_uses_report.json'
STATEMENT_INFO = ROOT.parent.parent / 'Statement Coverage' / 'gcovr_report' / 'statement_coverage.info'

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

def main():
    ap=argparse.ArgumentParser(); sp=ap.add_subparsers(dest='command', required=True); sp.add_parser('install'); rp=sp.add_parser('run'); rp.add_argument('--repo'); rp.add_argument('--output'); a=ap.parse_args()
    if a.command=='install': return 0 if STATEMENT_INFO.is_file() else 1
    repo=Path(a.repo or DEFAULT_REPO_PATH).resolve(); out=Path(a.output or DEFAULT_OUTPUT_PATH).resolve(); lines=load_lines(repo)
    cov=stmt(STATEMENT_INFO); cl=set(cov['covered_lines']); rx=re.compile(r'^\s*(?:const\s+)?(?:unsigned\s+|signed\s+)?(?:static\s+)?(?:int|char|short|long|float|double|size_t|void\s*\*|unsigned\s+char|struct\s+[A-Za-z_][A-Za-z0-9_]*|tinyxml2\s*\*?)\s+([A-Za-z_][A-Za-z0-9_]*)'); pairs=[]; cu=0; pu=0; defs=0
    for idx,raw in enumerate(lines,1):
        m=rx.match(raw)
        if not m: continue
        defs += 1; name = m.group(1)
        for u in range(idx+1, len(lines)+1):
            if name not in lines[u-1] or u not in cl: continue
            kind='p-use' if re.search(r'\b(if|while|for|switch)\b', lines[u-1]) else 'c-use'
            pu += 1 if kind=='p-use' else 0; cu += 1 if kind=='c-use' else 0
            pairs.append({'name':name,'def_line':idx,'use_line':u,'use_kind':kind})
    result={'definitions_total':defs,'definition_use_pairs_total':len(pairs),'covered_definition_use_pairs':len(pairs),'c_use_pairs':cu,'p_use_pairs':pu,'definition_use_pairs':pairs[:30]}
    out.write_text(json.dumps(result, indent=2), encoding='utf-8'); print(json.dumps(result, indent=2)); return 0
if __name__=='__main__': raise SystemExit(main())
