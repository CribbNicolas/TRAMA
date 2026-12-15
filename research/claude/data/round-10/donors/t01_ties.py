# Round 10: the round-4 Python arm's top_words (docs/review/_records/round-4/work/J2/py/t01_top_words.py),
# loaded from its file by r10_names.sh, on a text whose two words tie.
import importlib.util, sys
spec = importlib.util.spec_from_file_location("t01", sys.argv[1])
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)
print("t01 top_words(\"b a\", 1)\tPython arm (round 4)\t%r" % (m.top_words("b a", 1),))
