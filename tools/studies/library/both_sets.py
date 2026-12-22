"""Hebra over Python on the 22 tasks of both sets, two samples each, and over Rust on the eleven fixed (T-027).

Usage:  python3 tools/studies/library/both_sets.py       (reads the runs library, library-fixed and trama-first)
"""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tools" / "eval"))
import arms  # noqa: E402

runs = ROOT / "docs" / "eval" / "runs"
new, fixed, first = (arms.read(runs / r) for r in ("library", "library-fixed", "trama-first"))
print("| Hebra, two samples | Tokens generated | Seconds | Dearer than twice Python in |\n|---|---|---|---|")
for effort, python in (("", first["python"]), ("+low", fixed["python@low"])):
    hebra = new["trama@hebra-lib" + effort] | fixed["trama@hebra-lib" + effort]
    other = new["python@low" if effort else "python"] | python
    dear = [t for t in hebra if arms.mean(hebra[t], "generated") > 2 * arms.mean(other[t], "generated")]
    print(f"| over Python, 22 tasks, {'low' if effort else 'high'} effort | {arms.ratio(hebra, other)} | {arms.ratio(hebra, other, 'seconds')} | {', '.join(dear)} |")
print(f"| over Rust, the 11 fixed tasks, high effort | {arms.ratio(fixed['trama@hebra-lib'], first['rust'])} | {arms.ratio(fixed['trama@hebra-lib'], first['rust'], 'seconds')} | |")
