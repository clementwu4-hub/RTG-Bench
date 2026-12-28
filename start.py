"""Local demo launcher. No downloads or package installation."""
from pathlib import Path
import subprocess,sys

ROOT=Path(__file__).resolve().parent
TASKS={'results':['mini/run.py','arena/compare.py'],'play':['arena/play.py'],'check':['verify.py']}

def run(task):
    for script in TASKS[task]:
        status=subprocess.call([sys.executable,'-I','-B','-S',str(ROOT/script)],cwd=ROOT)
        if status:
            if task=='play':print('Check that Python has Tk and a desktop is available.')
            return status
    return 0

if __name__=='__main__':
    if sys.argv[1:]:
        if len(sys.argv)!=2 or sys.argv[1] not in TASKS:raise SystemExit('Choose results, play or check')
        raise SystemExit(run(sys.argv[1]))
    while True:
        try:
            choice=input('\nRTG-Bench   1 Results   2 Play   3 Check   Q Exit\n> ').strip().lower()
        except (EOFError,KeyboardInterrupt):
            break
        if choice=='q':break
        if choice in ('1','2','3'):run(tuple(TASKS)[int(choice)-1])
