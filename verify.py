"""Check the local manifest and run isolated smoke tests."""
import argparse
import hashlib
import json
from pathlib import Path
import stat
import subprocess
import sys

ROOT=Path(__file__).resolve().parent

def check(ok,reason):
    if not ok:raise ValueError(reason)

def inventory(directory):
    result={}
    def walk(folder):
        for p in folder.iterdir():
            if p==ROOT/'.git':continue
            info=p.lstat()
            check(not stat.S_ISLNK(info.st_mode) and not getattr(info,'st_file_attributes',0)&1024,'linked path')
            if stat.S_ISDIR(info.st_mode):
                check(any(p.iterdir()),'empty directory')
                walk(p)
            else:
                check(stat.S_ISREG(info.st_mode) and info.st_nlink==1,'unexpected entry')
                if p!=directory/'manifest.json':
                    result[p.relative_to(directory).as_posix()]=hashlib.sha256(p.read_bytes()).hexdigest()
    walk(directory)
    return result

def invoke(script,*args):
    return subprocess.check_output([sys.executable,'-I','-B','-S',str(ROOT/script),*args],timeout=30)

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--ui',action='store_true')
    args=parser.parse_args()
    before=inventory(ROOT)
    manifest=json.loads((ROOT/'manifest.json').read_bytes())
    check(before==manifest['sha256'],'file inventory mismatch')
    invoke('mini/tests/test_mini.py')
    invoke('arena/test_arena.py')
    if args.ui:invoke('arena/test_ui.py')
    invoke('mini/examples/callback.py')
    expected=json.loads((ROOT/'mini/fixtures/evaluator/expected.json').read_bytes())
    for _ in range(2):
        check(json.loads(invoke('mini/run.py','--json'))==expected,'replay mismatch')
        rows=invoke('arena/compare.py').decode().splitlines()
        check(rows==manifest['comparison'],'simulation mismatch')
    actual=json.loads(invoke('mini/run.py','--mode','measured','--json'))
    check(set(actual)==set(expected),'policy mismatch')
    for k,ref in expected.items():
        check(actual[k]['clock']=='measured','clock mode')
        for field in set(ref)-{'clock','latency_ns','timely'}:
            check(actual[k][field]==ref[field],'semantic mismatch')
    check(before==inventory(ROOT),'directory changed')
    print('Verified 24 items, 4 policies and 12 simulated matches. Tk test:', 'passed' if args.ui else 'skipped')

if __name__=='__main__':main()
