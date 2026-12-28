"""Offline acceptance tests. Run directly with -I -B -S."""
import json,sys,unittest
from pathlib import Path
from unittest.mock import patch
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from rtg import core as c
from rtg.agents import AGENTS,model_adapter

class Mini(unittest.TestCase):
    def test_reference(self):
        rows=c.inputs()
        refs=c.reference()
        self.assertEqual(len(set(r['bits'] for r in refs.values())),12)
        for item in rows:
            r=refs[item['id']]
            a,b,z=r['fields']
            self.assertEqual(set(item),{'id','text'})
            self.assertTrue(item['text'].startswith(f'Inputs {a} and {b}.'))
            self.assertTrue(item['text'].endswith(f'if {z} is active.'))
            op=AGENTS['dictionary'](item['text'])
            for state in range(256):
                x,y,t=[bool(state & (1<<(ord(k)-97))) for k in (a,b,z)]
                result={'and':x and y,'or':x or y,'xor':x!=y}[op]!=t
                self.assertEqual(result,(int(r['bits'],16)>>state)&1)
    def test_replay(self):
        expected=json.loads((c.BASE/'evaluator/expected.json').read_bytes())
        for name,fn in AGENTS.items():
            events=c.collect(fn)
            self.assertEqual(c.score(reversed(events),'replay'),expected[name])
    def test_strict(self):
        for ms in c.BUDGETS:
            for offset in (-1,0,1):
                clock=iter([7,7+ms*1000000+offset]*24)
                r=c.score(c.collect(AGENTS['dictionary'],clock.__next__))
                self.assertEqual(r['timely'][str(ms)],24 if offset<0 else 0)
    def test_public_only(self):
        prompts=[]
        def generate(text):
            prompts.append(text)
            return ' OR '
        with patch.object(c,'reference',side_effect=AssertionError),patch.object(c,'load',wraps=c.load) as loader:
            events=c.collect(model_adapter(generate))
            loader.assert_called_once_with('public/inputs.json',c.PUBLIC)
        self.assertEqual(prompts,[x['text'] for x in c.inputs()])
        self.assertEqual(c.score(events)['exact'],8)
    def test_missing(self):
        r=c.score([])
        self.assertEqual((r['n'],r['valid'],r['latency_ns']['50']),(24,0,None))
        r=c.score(c.collect(AGENTS['dictionary'])[:-1])
        self.assertEqual((r['n'],r['exact'],r['complete_triplets'],r['valid_pairs']),(24,23,7,11))
    def test_abstain(self):
        for raw in ('unknown',None,{'op':'or'}):
            r=c.score(c.collect(lambda _:raw))
            self.assertEqual((r['dispatched'],r['valid'],r['exact'],r['valid_pairs']),(24,0,0,0))
    def test_corrupt(self):
        e=c.collect(AGENTS['fixed_or'])[0]
        for bad in ([e,e],[dict(e,id='bad')],[dict(e,op='bad')],[dict(e,elapsed_ns=True)],
                    [dict(e,elapsed_ns=-1)],[dict(e,extra=0)]):
            with self.assertRaises(ValueError):c.score(bad)
    def test_integrity(self):
        with self.assertRaises(ValueError):c.load('public/inputs.json',c.REFERENCE)
    def test_clock(self):
        clock=iter([t for n in range(1,25) for t in (100*n,101*n)])
        self.assertEqual(c.score(c.collect(AGENTS['fixed_or'],clock.__next__))['latency_ns'],
                         {'50':12,'95':23,'99':24})

if __name__=='__main__':unittest.main()
