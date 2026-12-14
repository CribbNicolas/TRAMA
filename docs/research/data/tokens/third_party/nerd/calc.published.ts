type Input = { a: number; b: number; op: number };
type Result = { ok: number } | { err: string };

function calc(input: Input): Result {
  if (input.op === 0) return { ok: input.a + input.b };
  if (input.op === 1) return { ok: input.a - input.b };
  if (input.op === 2) return { ok: input.a * input.b };
  if (input.op === 3) return { ok: input.a / input.b };
  return { err: "unknown" };
}
