type ConfigError =
  | { kind: "missing-equals"; line: number }
  | { kind: "empty-key"; line: number };

function parse(text: string): Map<string, string> {
  const out = new Map<string, string>();
  const lines = text.split("\n");
  for (let i = 0; i < lines.length; i++) {
    const line = lines[i].trim();
    if (line === "" || line.startsWith("#")) continue;
    const eq = line.indexOf("=");
    if (eq === -1) throw { kind: "missing-equals", line: i + 1 } satisfies ConfigError;
    const key = line.slice(0, eq).trim();
    if (key === "") throw { kind: "empty-key", line: i + 1 } satisfies ConfigError;
    out.set(key, line.slice(eq + 1).trim());
  }
  return out;
}
