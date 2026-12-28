"""Optional Tk smoke test, window remains hidden."""
import sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
import play

class Interface(unittest.TestCase):
    def test_controls(self):
        root=play.tk.Tk()
        root.withdraw()
        self.addCleanup(root.destroy)
        d=play.Demo(root)
        root.update_idletasks()
        d.ms.set(300)
        d.policy.set(play.NAMES[2])
        self.assertEqual((d.game.policy,d.game.latency),('dictionary',300))
        d.toggle()
        d.last-=.12
        d.loop()
        tick=d.game.tick
        self.assertGreater(tick,0)
        d.toggle()
        d.loop()
        self.assertEqual(d.game.tick,tick)
        d.reset()
        self.assertEqual((d.game.tick,d.seed),(0,35))
        d.change()
        self.assertEqual(d.seed,36)
        while not d.game.pending:d.game.step()
        d.draw()
        d.game.run()
        d.draw()
        d.toggle()
        self.assertEqual(d.game.tick,0)
        self.assertTrue(d.running)
        for c in [d.side,d.head]:
            x,y,u,v=c.bbox('live')
            self.assertTrue(x>=0 and y>=0 and u<=int(c['width']) and v<=int(c['height']))

if __name__=='__main__':unittest.main()
