import sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from engine import Match,POLICIES,END,CELLS,HOME,delay,decide,distances

class ArenaTests(unittest.TestCase):
    def test_policies(self):
        self.assertEqual([decide(p,'two active',1,0) for p in POLICIES],[0,1,0])
        self.assertEqual([decide(p,'any active',1,0) for p in POLICIES],[0,1,1])
    def test_boundary(self):
        self.assertEqual([delay(x) for x in (0,140,141,160)],[0,7,8,8])
        for ms,status in [(140,'ok'),(141,'late'),(160,'late')]:
            g=Match(1,'dictionary',ms)
            g.pickup(0)
            for _ in range(8):g.step()
            self.assertEqual(g.events[0]['status'],status)
    def test_inflight(self):
        g=Match(1,'dictionary',100)
        g.pickup(0)
        g.configure('script',600)
        for _ in range(8):g.step()
        self.assertEqual(g.events[0]['status'],'ok')
        self.assertEqual(g.events[0]['policy'],'dictionary')
    def test_repeat(self):
        a,b=Match(),Match()
        self.assertEqual(a.run(),b.run())
        self.assertEqual(a.events,b.events)
        self.assertEqual(a.tick,END)
        a.step()
        self.assertEqual(a.tick,END)
    def test_play(self):
        self.assertEqual(set(distances(HOME[0])),CELLS)
        g=Match()
        for _ in range(END):
            g.step()
            self.assertTrue(all(p in CELLS for p in g.pos))
            if g.pending:self.assertEqual(g.pending['unit'],g.carrier)
        for i in range(2):
            self.assertGreater(g.score[i],0)
            self.assertLessEqual(g.score[i],g.stats[i]['ok'])
            self.assertEqual(sum(g.stats[i].values()),sum(e['unit']//2==i for e in g.events))
    def test_latency(self):
        g=Match(latency=600)
        g.run()
        self.assertGreater(g.stats[0]['late'],0)
        self.assertEqual(g.stats[0]['ok'],0)
        self.assertEqual(g.score[0],0)
    def test_invalid(self):
        for x in [-1,True,1001]:
            with self.assertRaises(ValueError):Match(latency=x)

if __name__=='__main__':unittest.main()
