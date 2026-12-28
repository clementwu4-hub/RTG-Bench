"""Relay field. Deterministic 20 ms simulation, no wall clock or I/O."""
from collections import deque
from functools import lru_cache
import random

STEP=20
MOVE=5
END=3000
HOME=((1,6),(19,6))
WALLS={(x,y) for x in (6,14) for y in (2,3,4,8,9,10)}
WALLS.update((x,y) for x in (9,10,11) for y in (3,9))
CELLS={(x,y) for x in range(21) for y in range(13)}-WALLS
POLICIES=('script','hybrid','dictionary')
WORDS=(('both','at least one','exactly one'),('two active','any active','a single active'))
WIDTHS=(100,160,200,260,400,600)

def decide(policy,phrase,a,b):
    if policy not in POLICIES:raise ValueError('policy')
    if phrase in WORDS[0]:
        op=WORDS[0].index(phrase)
    elif phrase in WORDS[1]:
        if policy=='script':return 0
        op=1 if policy=='hybrid' else WORDS[1].index(phrase)
    else:raise ValueError('phrase')
    return (a & b,a | b,a ^ b)[op]

def delay(ms):
    if type(ms)!=int or not 0<=ms<=1000:raise ValueError('delay')
    return (ms+STEP-1)//STEP

@lru_cache(maxsize=273)
def distances(goal):
    d={goal:0}
    q=deque([goal])
    while q:
        x,y=q.popleft()
        for p in ((x+1,y),(x-1,y),(x,y+1),(x,y-1)):
            if p in CELLS and p not in d:
                d[p]=d[x,y]+1
                q.append(p)
    return d

def stride(p,goal):
    x,y=p
    d=distances(goal)
    return min((v for v in (p,(x,y-1),(x,y+1),(x+1,y),(x-1,y)) if v in CELLS),key=d.get)

class Match:
    def __init__(self,seed=35,policy='hybrid',latency=80):
        self.seed=seed
        self.configure(policy,latency)
        self.tick=0
        self.score=[0,0]
        self.stats=[dict(ok=0,wrong=0,late=0) for _ in HOME]
        self.pos=[(1,4),(1,8),(19,4),(19,8)]
        self.previous=self.pos[:]
        self.stun=[0]*4
        self.roles=['seek']*4
        self.carrier=self.pending=None
        self.events=[]
        self.round=0
        self.spawn()

    def configure(self,policy,latency):
        if policy not in POLICIES:raise ValueError('policy')
        delay(latency)
        self.policy=policy
        self.latency=latency

    def spawn(self):
        self.flag=(10,(6,1,11,5,7)[(self.seed+self.round)%5])
        self.round+=1
        self.carrier=None

    def pickup(self,i):
        self.carrier=i
        j=len(self.events)
        rng=random.Random(self.seed*100000+j)
        op=rng.randrange(3)
        phrase=WORDS[rng.randrange(2)][op]
        a,b=rng.randrange(2),rng.randrange(2)
        width=WIDTHS[(j+self.seed)%len(WIDTHS)]
        policy,ms=(self.policy,self.latency) if i<2 else ('script',20)
        self.pending=dict(unit=i,opened=self.tick,close=self.tick+width//STEP,width=width,
                          arrival=self.tick+delay(ms),policy=policy,phrase=phrase,a=a,b=b,
                          answer=decide(policy,phrase,a,b),target=int((a+b==2,a+b>0,a+b==1)[op]))
        self.roles[i]='wait'

    def step(self):
        if self.tick>=END:return
        self.tick+=1
        p=self.pending
        if p and self.tick==p['close']:
            i=self.carrier
            status='late' if p['arrival']>=self.tick else 'ok' if p['answer']==p['target'] else 'wrong'
            self.stats[i//2][status]+=1
            self.events.append(dict(p,status=status))
            self.pending=None
            if status!='ok':
                self.flag=self.pos[i]
                self.stun[i]=self.tick+50
                self.carrier=None
        if self.tick%MOVE:return
        old=self.pos[:]
        self.previous=old
        c=self.carrier
        for i,pos in enumerate(old):
            team=i//2
            if self.stun[i]>self.tick:
                self.roles[i]='stun'
                continue
            if c is None:
                goal=self.flag
                self.roles[i]='seek'
            elif i==c:
                if self.pending:continue
                goal=HOME[team]
                self.roles[i]='return'
            elif team==c//2:
                # Screen the closest pursuer.
                goal=min((old[j] for j in range(4) if j//2!=team),key=distances(old[c]).get)
                self.roles[i]='escort'
            else:
                goal=old[c]
                self.roles[i]='chase'
            if i!=c and c is not None and self.tick%15==0:continue
            self.pos[i]=stride(pos,goal)
        if c is not None and not self.pending:
            escort=c^1
            for i in range(4):
                if (i//2!=c//2 and self.pos[i]==self.pos[escort]
                        and self.stun[escort]<=self.tick and self.stun[i]<=self.tick):
                    self.stun[i]=self.tick+20
                    self.stun[escort]=self.tick+20
                    break
        if c is None:
            eligible=[i for i in range(4) if self.pos[i]==self.flag and self.stun[i]<=self.tick]
            if eligible:self.pickup(eligible[(self.seed+len(self.events))%len(eligible)])
        elif not self.pending and self.pos[c]==HOME[c//2]:
            self.score[c//2]+=1
            self.spawn()
        elif not self.pending:
            for i in range(4):
                if i//2!=c//2 and self.pos[i]==self.pos[c] and self.stun[i]<=self.tick:
                    self.stun[c]=self.tick+50
                    self.flag=self.pos[c]
                    self.carrier=None
                    break

    def run(self):
        while self.tick<END:self.step()
        return self.score,self.stats
