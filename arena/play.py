"""Desktop demo. Run with python -I -B -S play.py."""
import sys,time
from pathlib import Path
import tkinter as tk
from tkinter import ttk
sys.path.insert(0,str(Path(__file__).resolve().parent))
from engine import Match,STEP,END,MOVE,HOME,WALLS,POLICIES

BG='#0c1623'
CARD='#152638'
INK='#eff6fc'
DIM='#a4b9cd'
TEAMS=('#55cfff','#ff8875')
GOLD='#ffcf55'
NAMES=('脚本','混合 · OR 回退','完整词典')
ROLES=dict(seek='抢旗',wait='判定',escort='掩护',chase='追击',stun='冷却',**{'return':'回防'})
RESULT=dict(ok='通过',wrong='答错',late='超时')
def loc(p):
    return (20+30*p[0],20+30*p[1])

class Demo:
    def __init__(self,root):
        self.root=root
        root.title('RTG-Bench   /   Relay Field')
        root.configure(bg=BG)
        root.resizable(False,False)
        root.bind('<space>',self.toggle)
        root.bind('<Escape>',lambda e:root.destroy())
        self.seed=35
        self.running=False
        self.policy=tk.StringVar(value=NAMES[1])
        self.ms=tk.IntVar(value=80)
        self.speed=tk.StringVar(value='1×')
        self.head=tk.Canvas(root,width=958,height=80,bg=BG,highlightthickness=0)
        self.head.grid(row=0,column=0,columnspan=2,padx=16)
        self.field=tk.Canvas(root,width=640,height=400,bg='#102e35',highlightthickness=0)
        self.field.grid(row=1,column=0,padx=(16,0))
        self.side=tk.Canvas(root,width=302,height=400,bg=CARD,highlightthickness=0)
        self.side.grid(row=1,column=1,padx=16)
        self.terrain()
        row=tk.Frame(root,bg=BG)
        row.grid(row=2,column=0,columnspan=2,pady=(14,2))
        def label(s):
            tk.Label(row,text=s,fg=DIM,bg=BG,font=('Microsoft YaHei',10)).pack(side='left',padx=5)
        def combo(var,opts,w):
            ttk.Combobox(row,textvariable=var,values=opts,width=w,state='readonly').pack(side='left',padx=3)
        def button(s,fn):
            b=tk.Button(row,text=s,command=fn,fg=INK,bg='#24435b',activebackground='#326080',
                        activeforeground=INK,relief='flat',width=8,pady=4)
            b.pack(side='left',padx=3)
            return b
        label('蓝队')
        combo(self.policy,NAMES,16)
        label('延迟 ms')
        tk.Scale(row,variable=self.ms,from_=0,to=600,resolution=10,orient='horizontal',length=165,
                 fg=INK,bg=BG,troughcolor=CARD,highlightthickness=0).pack(side='left')
        label('倍速')
        combo(self.speed,('1×','2×','4×'),4)
        self.start=button('开始',self.toggle)
        button('同种子重置',self.reset)
        button('下一场景',self.change)
        tk.Label(root,bg=BG,fg=DIM,font=('Microsoft YaHei',10),
            text='模拟延迟 · 无模型推理    |    蓝队设置下次拾旗生效    |    及时判对并带回基地得 1 分    |    空格 开始/暂停    Esc 退出').grid(row=3,column=0,columnspan=2,pady=(5,15))
        self.reset()
        self.ms.trace_add('write',self.settings)
        self.policy.trace_add('write',self.settings)
        self.root.after(20,self.loop)

    def settings(self,*_):
        if self.policy.get() in NAMES:
            self.game.configure(POLICIES[NAMES.index(self.policy.get())],self.ms.get())
            self.draw()

    def terrain(self):
        c=self.field
        for x in range(21):
            for y in range(13):
                a,b=loc((x,y))
                c.create_rectangle(a-15,b-15,a+15,b+15,outline='#20404a',fill='#12333b' if (x+y)%2 else '#14373e')
        c.create_line(320,5,320,395,fill='#51898b',dash=(5,6))
        c.create_oval(275,155,365,245,outline='#51898b',width=2)
        for i,p in enumerate(HOME):
            a,b=loc(p)
            c.create_rectangle(a-38,b-74,a+38,b+74,outline=TEAMS[i],width=2)
            c.create_rectangle(a-13,b-13,a+13,b+13,outline=TEAMS[i],width=3)
        for p in WALLS:
            a,b=loc(p)
            c.create_rectangle(a-14,b-14,a+14,b+14,fill='#405c6a',outline='#6a838e')
            c.create_line(a-12,b-10,a+12,b-10,fill='#9bb2b7',width=2)

    def change(self):
        self.seed+=1
        self.reset()

    def reset(self):
        self.running=False
        self.game=Match(self.seed,POLICIES[NAMES.index(self.policy.get())],self.ms.get())
        self.start.config(text='开始')
        self.draw()

    def toggle(self,event=None):
        if self.game.tick==END:self.reset()
        self.running=not self.running
        self.last=time.monotonic()
        self.acc=0
        self.start.config(text='暂停' if self.running else '继续')
        self.draw()
        return 'break'

    def loop(self):
        if self.running:
            now=time.monotonic()
            self.acc+=min(now-self.last,.2)*1000*int(self.speed.get()[0])
            self.last=now
            self.game.configure(POLICIES[NAMES.index(self.policy.get())],self.ms.get())
            while self.acc>=STEP and self.game.tick<END:
                self.game.step()
                self.acc-=STEP
            if self.game.tick==END:
                self.running=False
                self.start.config(text='重赛')
            self.draw()
        self.root.after(20,self.loop)

    def draw(self):
        g=self.game
        def text(c,x,y,s,size=11,color=INK,anchor='w'):
            c.create_text(x,y,text=s,font=('Microsoft YaHei',size,'bold'),fill=color,anchor=anchor,tags='live')
        c=self.field
        h=self.head
        d=self.side
        for view in (h,c,d):view.delete('live')
        text(h,5,25,'RTG  /  RELAY FIELD',15)
        text(h,5,55,f'2 v 2    ·    场景 {self.seed}    ·    20 ms 步长',10,DIM)
        text(h,475,37,f'{g.score[0]}   :   {g.score[1]}',26,INK,'center')
        text(h,389,38,'蓝队',13,TEAMS[0],'e')
        text(h,561,38,'红队',13,TEAMS[1])
        status='结束' if g.tick==END else '运行中' if self.running else '暂停' if g.tick else '就绪'
        text(h,950,38,f'{status}    {(END-g.tick)*STEP/1000:04.1f} s',15,GOLD,'e')
        def flag(x,y):
            c.create_line(x,y,x,y-25,fill=GOLD,width=3,tags='live')
            c.create_polygon(x,y-25,x+17,y-19,x,y-13,fill=GOLD,tags='live')
        if g.carrier is None:flag(*loc(g.flag))
        for i,p in enumerate(g.pos):
            x,y=loc(p)
            a,b=loc(g.previous[i])
            phase=1 if g.tick==END else g.tick%MOVE/MOVE
            x,y=a+(x-a)*phase,b+(y-b)*phase
            if g.pos.count(p)>1:
                x+=-9 if i<2 else 9
                y+=-9 if i%2==0 else 9
            col=TEAMS[i//2] if g.stun[i]<=g.tick else DIM
            c.create_oval(x-11,y-11,x+11,y+11,fill=col,outline=BG,width=2,tags='live')
            text(c,x,y,i%2+1,10,BG,'center')
            if i==g.carrier:flag(x-4,max(26,y-10))
        for i,r in enumerate(g.stats):
            y=25+i*90
            n=sum(r.values())
            pct=f"{r['ok']/n:.1%}" if n else '—'
            title=('蓝 · '+NAMES[POLICIES.index(g.policy)]+' '+str(g.latency)+' ms') if not i else '红 · 脚本 20 ms'
            text(d,14,y,title,10,TEAMS[i])
            text(d,14,y+26,f"及时正确 {pct}   错 {r['wrong']}   超时 {r['late']}",10)
            text(d,14,y+50,'    '.join(f'{k%2+1}  {ROLES[g.roles[k]]}' for k in (2*i,2*i+1)),10,DIM)
        text(d,14,204,'当前战术窗口',11,GOLD)
        p=g.pending
        if p:
            rem=(p['close']-g.tick)*STEP
            decision=str(p['answer']) if g.tick>=p['arrival'] else '等待'
            text(d,285,204,'输出 '+decision,10,TEAMS[p['unit']//2],'e')
            text(d,14,231,f"{p['phrase']}   [{p['a']}, {p['b']}]   ·   {rem} ms",10)
            d.create_rectangle(14,249,14+270*rem/p['width'],255,fill=GOLD,outline='',tags='live')
        else:text(d,14,235,'护送旗帜回基地' if g.carrier is not None else '等待拾旗',10,DIM)
        text(d,14,282,'判定记录   到达 / 截止',10,DIM)
        for i,e in enumerate(reversed(g.events[-4:])):
            k=e['unit']//2
            text(d,14,307+23*i,f"{'蓝红'[k]}{e['unit']%2+1}   {(e['arrival']-e['opened'])*STEP} / {e['width']} ms    {RESULT[e['status']]}",10,TEAMS[k])

if __name__=='__main__':
    root=tk.Tk()
    Demo(root)
    root.mainloop()
