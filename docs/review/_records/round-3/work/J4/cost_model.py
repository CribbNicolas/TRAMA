#!/usr/bin/env python3
"""Cost model of one agent run (J4 review). Tokens are o200k_base units unless a tokenizer factor is applied.
Prices: USD per million tokens (input, cache write, cache read, output), read 2026-12-14 from
platform.claude.com/docs/en/about-claude/pricing and developers.openai.com/api/docs/models/gpt-5.5."""
from dataclasses import dataclass, replace
PRICES = {
    # name: (in, cache_write, cache_read, out, tokenizer factor vs o200k [ASSUMED except 1.0])
    "sonnet-5.5": (2.0, 2.5, 0.10, 10.0, 1.5),
    "opus-5.5":   (4.0, 5.0, 0.20, 20.0, 1.5),
    "sonnet-4.6": (3.0, 3.75, 0.30, 15.0, 1.15),
    "gpt-5.5":    (5.0, 5.0, 0.50, 30.0, 1.0),
    "gemini-3.1-pro": (2.0, 2.0, 0.20, 12.0, 1.0),   # ai.google.dev pricing; tokenizer factor unknown, 1.0 assumed
}

@dataclass
class Arm:
    name: str
    surface: int          # tool definitions + server instructions, always loaded
    reference: int        # tokens of reference loaded as a tool result
    p_ref: float          # probability the reference is loaded (costs one extra call)
    code: int             # tokens of code per attempt, as a JSON argument
    reason_first: int     # reasoning + prose tokens before the first attempt
    reason_retry: int     # reasoning tokens per retry
    fails: float          # expected failed attempts per run
    lookups: float        # expected find/view calls
    @property
    def n(self): return self.fails

@dataclass
class Task:
    name: str
    harness: int          # system prompt of the agent
    prompt: int
    sigs: int             # signatures of external tools / existing definitions, inline
    result_ok: int        # tokens of the successful tool result
    result_err: int       # tokens of a diagnostic answer
    lookup_out: int = 50
    lookup_res: int = 150
    final_out: int = 150

def run_cost(task: Task, arm: Arm, price, cache=True, parts=False):
    pin, pw, pr, pout, k = price
    # sequence of calls: each is (output tokens, tokens appended to context after the call as tool result)
    calls = []
    if arm.p_ref: calls.append((40 * arm.p_ref, arm.reference * arm.p_ref, "ref"))
    for _ in range(int(arm.lookups)): calls.append((task.lookup_out, task.lookup_res, "lookup"))
    frac = arm.lookups - int(arm.lookups)
    if frac: calls.append((task.lookup_out * frac, task.lookup_res * frac, "lookup"))
    calls.append((arm.reason_first + arm.code, task.result_err if arm.fails > 0 else task.result_ok, "attempt"))
    # expected retries, fractional retries scale the call
    full, part = int(arm.fails), arm.fails - int(arm.fails)
    retry = [(1.0, "retry")] * full + ([(part, "retry")] if part else [])
    for i, (w, lab) in enumerate(retry):
        calls.append((w * (arm.reason_retry + arm.code), w * (task.result_ok if i == len(retry) - 1 else task.result_err), lab))
    calls.append((task.final_out, 0, "final"))
    ctx_cached = 0.0
    ctx = (task.harness + arm.surface + task.prompt + task.sigs) * k
    cost = {"input_fresh": 0.0, "input_cached": 0.0, "output": 0.0}
    by = {}
    tin = tout = 0.0
    weight_seen = 1.0
    for out, res, lab in calls:
        w = 1.0
        fresh = ctx - ctx_cached
        c_in = (ctx_cached * pr + fresh * pw) if cache else ctx * pin
        c_out = out * k * pout
        cost["input_cached"] += ctx_cached * pr if cache else 0
        cost["input_fresh"] += fresh * pw if cache else ctx * pin
        cost["output"] += c_out
        by[lab] = by.get(lab, 0) + c_in + c_out
        tin += ctx; tout += out * k
        ctx_cached = ctx
        ctx += (out + res) * k
    total = sum(cost.values()) / 1e6
    if parts: return total, {a: b / 1e6 for a, b in cost.items()}, {a: b / 1e6 for a, b in by.items()}, tin, tout, len(calls)
    return total

SCRIPT_BARE = Task("script, bare eval harness", harness=800, prompt=300, sigs=300, result_ok=150, result_err=80)
SCRIPT_REAL = Task("script, inside a coding agent", harness=15000, prompt=300, sigs=300, result_ok=150, result_err=80)
DEF_BARE    = Task("definition, bare eval harness", harness=800, prompt=400, sigs=200, result_ok=60, result_err=110)
DEF_REAL    = Task("definition, inside a coding agent", harness=15000, prompt=400, sigs=200, result_ok=60, result_err=110)

# stage 1a serves trama_run only: 253 + 839. Control gets the same tool and instructions of equal size (docs/eval).
CTRL_S  = Arm("python-subset", surface=253 + 839, reference=0, p_ref=0, code=130, reason_first=400, reason_retry=250, fails=0.3, lookups=0)
T_OPT_S = Arm("trama optimistic", 253 + 839, 2534, 0.0, 121, 400, 250, 0.3, 0)       # code -7% (annex D, JSON), no reference, same fails
T_MID_S = Arm("trama central",    253 + 839, 2534, 1.0, 130, 460, 290, 0.8, 0)       # reference loaded, reasoning x1.15, +0.5 retry
T_PES_S = Arm("trama pessimistic",253 + 839, 2534, 1.0, 137, 520, 325, 1.5, 0)       # reasoning x1.3 (Wu et al.), +1.2 retries, code +5%

# definitions: four tools 1265 + 839; control code is typed Python (+25% tokens on the one sample that has hints)
CTRL_D  = Arm("python-subset", 1265 + 839, 0, 0, 300, 700, 350, 0.7, 1.5)
T_OPT_D = Arm("trama optimistic", 1265 + 839, 2534, 0.5, 240, 700, 350, 0.5, 1.0)    # code -20%, fewer wrong programs, fewer lookups
T_MID_D = Arm("trama central",    1265 + 839, 2534, 1.0, 270, 800, 400, 1.2, 1.5)
T_PES_D = Arm("trama pessimistic",1265 + 839, 2534, 1.0, 300, 910, 455, 2.5, 2.0)

def table(task, ctrl, arms):
    print(f"\n== {task.name}")
    for pname, price in PRICES.items():
        for cache in (True, False):
            base, parts, by, tin, tout, n = run_cost(task, ctrl, price, cache, parts=True)
            row = [f"{pname:10s} {'cache' if cache else 'nocache'}: control ${base:.4f} ({n} calls, {tin/1000:.1f}k in, {tout/1000:.2f}k out, output share {parts['output']/base:.0%})"]
            for a in arms:
                row.append(f"{a.name.split()[1]} x{run_cost(task, a, price, cache)/base:.2f}")
            print("  " + " | ".join(row))

def direct_share(task, ctrl, price, cache=True, delta=0.07):
    """Share of the run's cost that the code tokens themselves account for (written once per attempt, then re-read)."""
    base = run_cost(task, ctrl, price, cache)
    nocode = run_cost(task, replace(ctrl, code=0), price, cache)
    return (base - nocode) / base, (base - nocode) / base * delta

if __name__ == "__main__":
    table(SCRIPT_BARE, CTRL_S, [T_OPT_S, T_MID_S, T_PES_S])
    table(SCRIPT_REAL, CTRL_S, [T_OPT_S, T_MID_S, T_PES_S])
    table(DEF_BARE, CTRL_D, [T_OPT_D, T_MID_D, T_PES_D])
    table(DEF_REAL, CTRL_D, [T_OPT_D, T_MID_D, T_PES_D])
    print("\n== share of run cost carried by code tokens (write + re-read), and what a 7% / 25% change of notation moves")
    for t, c, d in ((SCRIPT_BARE, CTRL_S, .07), (SCRIPT_REAL, CTRL_S, .07), (DEF_BARE, CTRL_D, .25), (DEF_REAL, CTRL_D, .25)):
        for p in ("sonnet-5.5", "gpt-5.5"):
            s, m = direct_share(t, c, PRICES[p], True, d)
            print(f"  {t.name:36s} {p:10s} code share {s:.1%}; a {d:.0%} change in code length moves {m:.2%} of cost")
    print("\n== decomposition of the pessimistic script ratio (sonnet-5.5, cache, bare harness)")
    p = PRICES["sonnet-5.5"]; base = run_cost(SCRIPT_BARE, CTRL_S, p)
    steps = [("code +5%", replace(CTRL_S, code=137)),
             ("+ reference loaded (2,534 tok, one call)", replace(CTRL_S, code=137, reference=2534, p_ref=1.0)),
             ("+ reasoning x1.3", replace(CTRL_S, code=137, reference=2534, p_ref=1.0, reason_first=520, reason_retry=325)),
             ("+ 1.2 more failed attempts", T_PES_S)]
    prev = base
    for lab, a in steps:
        c = run_cost(SCRIPT_BARE, a, p); print(f"  {lab:45s} x{c/base:.3f}  (+{(c-prev)/base:.1%})"); prev = c
    print("\n== one extra round trip, in dollars and in tokens of always-loaded text it would pay for (6-call conversation)")
    for pname, (pin, pw, pr, pout, k) in PRICES.items():
        for ctx in (3000, 20000):
            trip = (ctx * k * pr + 300 * k * pout + 100 * k * pw) / 1e6      # re-read context, 300 tokens of reasoning+code, 100 of result
            per_tok = k * (pw + 5 * pr) / 1e6                                 # one always-loaded token over 6 calls
            print(f"  {pname:10s} ctx {ctx:6d}: round trip ${trip:.4f} = {trip/per_tok:6.0f} always-loaded tokens; prelude (339) costs ${339*per_tok:.4f} -> pays if it avoids one trip in {trip/(339*per_tok):.1f} conversations")
    print("\n== ADR-0003: output saved by the short form against one T3010 round trip (definition of 100 tokens, +11% canonical)")
    for pname, (pin, pw, pr, pout, k) in PRICES.items():
        save = 11 * k * pout / 1e6
        readback = 11 * k * (pw + 3 * pr) / 1e6
        trip = (6000 * k * pr + 150 * k * pout + 60 * k * pw) / 1e6
        print(f"  {pname:10s} saves ${save:.6f} per write; reading the canonical extra back costs ${readback:.6f}; one round trip ${trip:.5f} = {trip/save:.0f} writes' saving")
    print("\n== staged budget in dollars (docs/eval: 50k tokens per script run; shares from the script model: 92% input, mostly cached)")
    for pname, price in PRICES.items():
        c, parts, by, tin, tout, n = run_cost(SCRIPT_BARE, T_MID_S, price, True, parts=True)
        per_tok = c / (tin + tout)
        print(f"  {pname:10s} model run {tin+tout:,.0f} billed tokens ${c:.4f} -> $/Mtok blended {per_tok*1e6:.2f}; steps 12M/36M/45M/270M = ${12e6*per_tok:,.0f} / ${36e6*per_tok:,.0f} / ${45e6*per_tok:,.0f} / ${270e6*per_tok:,.0f}")

    print("\n== sensitivity: the control also loads a reference of 600 tokens in its prefix; TRAMA's reference preloaded in the prefix (no call)")
    for task in (SCRIPT_BARE, SCRIPT_REAL):
        for pname in ("sonnet-5.5", "gpt-5.5", "gemini-3.1-pro"):
            p = PRICES[pname]
            ctrl = replace(CTRL_S, surface=CTRL_S.surface + 600)
            base = run_cost(task, ctrl, p)
            pre = lambda a: replace(a, surface=a.surface + 2534, p_ref=0.0)
            print(f"  {task.name:32s} {pname:14s} optimistic x{run_cost(task, pre(T_OPT_S), p)/base:.2f} | central x{run_cost(task, pre(T_MID_S), p)/base:.2f} | pessimistic x{run_cost(task, pre(T_PES_S), p)/base:.2f} | reference only x{run_cost(task, pre(CTRL_S), p)/base:.2f}")
    print("\n== 1.3x output tokens (Wu et al.) expressed as a ratio of dollars, input unchanged: 1 + 0.3 * output share")
    for task, ctrl in ((SCRIPT_BARE, CTRL_S), (SCRIPT_REAL, CTRL_S), (DEF_BARE, CTRL_D), (DEF_REAL, CTRL_D)):
        for pname in ("sonnet-5.5", "gpt-5.5"):
            base, parts, *_ = run_cost(task, ctrl, PRICES[pname], True, parts=True)
            sh = parts["output"] / base
            print(f"  {task.name:36s} {pname:10s} output share {sh:.0%} -> x{1+0.3*sh:.2f}; a dollar ratio of 1.3 needs output x{1+0.3/sh:.2f}")
    print("\n== fixed surface per 6-call conversation, cached, sonnet-5.5 (o200k tokens x1.5)")
    pin, pw, pr, pout, k = PRICES["sonnet-5.5"]
    for lab, tok in (("TRAMA stage 1a: trama_run + instructions", 1092), ("TRAMA four tools + instructions", 2104), ("  + reference", 4638), ("Cloudflare search+execute (their figure)", 1000), ("10 tools at ~950 each (Anthropic's 58-tool example)", 9500), ("58 tools (Anthropic's example)", 55000)):
        print(f"  {lab:52s} {tok:6d} tok  ${tok*k*(pw+5*pr)/1e6:.4f}")
    print("\n== geometric against arithmetic: 8% of TRAMA runs loop to 10x the cost, everything else equal")
    import math
    print(f"  ratio of geometric means x{math.exp(0.08*math.log(10)):.2f}; ratio of total cost x{0.92+0.08*10:.2f}")
