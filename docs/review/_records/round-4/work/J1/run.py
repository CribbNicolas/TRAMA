import os, subprocess, sys
# usage: run.py "cmd args" ... ; prints the program's lines plus peak RSS of that process
for cmd in sys.argv[1:]:
    p = subprocess.Popen(cmd.split(), stdout=subprocess.PIPE)
    out = p.stdout.read().decode()
    _, status, ru = os.wait4(p.pid, 0)
    for line in out.strip().splitlines():
        print(f"{line}  peak_mb {ru.ru_maxrss/1024:.0f}" + ("" if status == 0 else f"  EXIT {status}"))
    sys.stdout.flush()
