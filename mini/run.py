"""Run the packaged synthetic fixture. No output files are written."""
import argparse,json,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from rtg.agents import AGENTS
from rtg.core import score,collect

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--mode',choices=['replay','measured'],default='replay')
    parser.add_argument('--json',action='store_true')
    args=parser.parse_args()
    results={k:score(collect(fn),args.mode) for k,fn in AGENTS.items()}
    if args.mode=='replay':
        expected=json.loads((ROOT/'fixtures/evaluator/expected.json').read_bytes())
        if results!=expected:raise SystemExit('Replay mismatch')
    if args.json:
        print(json.dumps(results,indent=2,sort_keys=True))
        return
    print('RTG-Bench mini |', 'synthetic replay (verified)' if args.mode=='replay' else 'local host timing')
    print('policy        exact/24  timely<100ms  complete/8  valid pairs/12')
    for name,r in results.items():
        print(f"{name:13} {r['exact']:8} {r['timely']['100']:13} {r['complete_triplets']:11} {r['valid_pairs']:15}")

if __name__=='__main__':main()
