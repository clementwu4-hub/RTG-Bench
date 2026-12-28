"""Headless, deterministic comparison of simulated policies."""
import argparse,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from engine import Match,POLICIES

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--seed',type=int,default=35)
    parser.add_argument('--ms',type=int,nargs='+',default=[80,150,300,600])
    args=parser.parse_args()
    if any(not 0<=ms<=1000 for ms in args.ms):parser.error('expected 0 to 1000 ms')
    print('Synthetic 2v2 | seed',args.seed,'| red = script 20 ms')
    print('blue         ms    score   ok wrong late   timely')
    for policy in POLICIES:
        for ms in args.ms:
            game=Match(args.seed,policy,ms)
            score,stats=game.run()
            s=stats[0]
            n=sum(s.values())
            rate=f'{s["ok"]/n:.1%}' if n else 'n/a'
            print(f'{policy:11} {ms:3}    {score[0]:2}-{score[1]:2}   {s["ok"]:2} {s["wrong"]:5} {s["late"]:4}   {rate}')

if __name__=='__main__':main()
