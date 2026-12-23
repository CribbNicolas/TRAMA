"""An MCP server with one tool, a shell in a running container: `python3 box.py CONTAINER`. Nothing else is reachable."""
import json
import subprocess
import sys

LIMIT, SHOWN = 1500, 24_000
TOOL = {"name": "bash", "description": "Run a bash command in the container that holds the repository, at /w/src, and get its exit code and output. Every call is a new shell. "
        f"Output over {SHOWN} characters loses its middle. A command is stopped after {LIMIT // 60} minutes. There is no network.",
        "inputSchema": {"type": "object", "properties": {"command": {"type": "string"}}, "required": ["command"]}}


def run(command: str) -> str:
    try:
        done = subprocess.run(["docker", "exec", "-w", "/w/src", sys.argv[1], "timeout", "-k", "10", str(LIMIT), "bash", "-c", command],
                              stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=LIMIT + 60)
        said, code = done.stdout.decode(errors="replace"), done.returncode
    except subprocess.TimeoutExpired:
        said, code = "", 124
    if len(said) > SHOWN:
        said = said[:SHOWN // 2] + f"\n[{len(said) - SHOWN} characters left out]\n" + said[-SHOWN // 2:]
    return f"exit code {code}\n{said}"


for line in sys.stdin:
    asked = json.loads(line)
    if asked.get("id") is None:
        continue
    method, result = asked["method"], {}
    if method == "initialize":
        result = {"protocolVersion": asked["params"]["protocolVersion"], "capabilities": {"tools": {}}, "serverInfo": {"name": "box", "version": "1"}}
    elif method == "tools/list":
        result = {"tools": [TOOL]}
    elif method == "tools/call":
        result = {"content": [{"type": "text", "text": run(asked["params"]["arguments"].get("command", ""))}]}
    print(json.dumps({"jsonrpc": "2.0", "id": asked["id"], "result": result}), flush=True)
