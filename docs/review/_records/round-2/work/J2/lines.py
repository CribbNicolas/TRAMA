import importlib.util, sys, pathlib
spec = importlib.util.spec_from_file_location("ce", "/home/claude/review/round-2/snapshot/tools/check_examples.py")
ce = importlib.util.module_from_spec(spec); spec.loader.exec_module(ce)
for f in sys.argv[1:]:
    for i, line in enumerate(pathlib.Path(f).read_text().splitlines(), 1):
        if not line.strip(): continue
        try:
            ce.parse(line + "\n"); r = "ok  "
        except Exception as e:
            r = "FAIL " + str(e)
        print(f"{pathlib.Path(f).stem}:{i} {r} | {line}")
