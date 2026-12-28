"""A local stub for the trusted synchronous model interface."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from rtg.agents import model_adapter
from rtg.core import collect,score

def generate(text):
    # Replace with a preloaded model returning a completion string.
    return 'OR' if 'at least one' in text else None

if __name__=='__main__':
    events=collect(model_adapter(generate))
    print('Measured CPU stub only',score(events))
