"""Read-only reuse of the previous application and E1 reference; never run a historical batch."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
V1 = ROOT / 'experiments/d0/v1'
E1TOOLS = ROOT / 'experiments/e1/v1'
for path in (V1, E1TOOLS):
    if str(path) not in sys.path:
        sys.path.append(str(path))
