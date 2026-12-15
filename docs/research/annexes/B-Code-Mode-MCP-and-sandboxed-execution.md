# Research B — Code Mode, MCP and sandboxed execution

Date: 2026-12-13. Target: TRAMA, a general-purpose, performance-oriented language whose primary author is an AI agent.
Claims are tagged **VERIFIED** (primary source fetched this session, URL given) or **INFERRED** (reasoning / secondary sources / prior knowledge).

Scope: what TRAMA's `run` tool (its Code Mode), its tool catalogue (ADR-0005), its MCP surface (ADR-0007) and its execution back end (ADR-0008) have to be designed against. §3 verifies what this design depends on in MCP 2026-07-28 and adds the exact Multi Round-Trip shapes. Several pages were served as stored copies; the copy date is given where it matters.

---

## 1. Cloudflare Code Mode

### 1.1 The original post (2025-09-26)

VERIFIED — https://blog.cloudflare.com/code-mode/ (Kenton Varda, Sunil Pai)

- The model gets **one tool that executes TypeScript**. MCP tool schemas are converted into TypeScript declarations and loaded into context: per tool an input interface, an output interface, and an async method on a `codemode` object, with doc comments taken from the schema. Output interfaces are often an open index signature (INFERRED: because most servers declare no output schema). At that time the whole API was loaded; on-demand discovery was announced as future work.
- Argument: models have seen far more real code than tool-call transcripts, and chaining tool calls through the model copies every intermediate result through the context.
- Sandbox: a fresh V8 isolate per run through the Worker Loader API (`env.LOADER.get(id, callback)`, with `compatibilityDate`, `mainModule`, `modules`, `env`, `globalOutbound`). Startup is described as a few milliseconds and a few megabytes; no pooling. `fetch()` and `connect()` throw; `globalOutbound: null` blocks all outbound traffic, or it can be routed through the parent.
- MCP servers appear in the sandbox as **bindings**; a call is an RPC back to the agent loop, which holds the credentials. Generated code never sees a key.
- Results come back as collected `console.log()` output.
- The post gives **no measurements**. Worker Loader was in closed beta.

### 1.2 `search()` + `execute()` (2026-02-20)

VERIFIED — https://blog.cloudflare.com/code-mode-mcp/ (Matt Carey)

- The MCP server for the whole Cloudflare API exposes **two tools**, each taking one string `code` (a JavaScript async arrow function). In `search` the code receives the OpenAPI `spec` (all `$ref` resolved) and returns the paths, methods or schemas it filtered; the spec never enters the context. In `execute` the code receives an authenticated `cloudflare.request()` client and can paginate and chain calls.
- Numbers: about **1,000 tokens** for the two tools, fixed regardless of endpoint count, against about **1.17 million tokens** for one native MCP tool per endpoint (2,500+ endpoints), stated as a 99.9 % reduction and measured with tiktoken. The page's meta description says "over 2 million", which disagrees with the body.
- Sandbox: Dynamic Worker isolate with no file system and no environment variables; external fetches off by default; the server is OAuth 2.1 and downscopes the token to what the user approved.
- Alternatives the author compares: client-side Code Mode (the client needs its own sandbox), CLIs (need a shell; wider attack surface), dynamic tool search (a search function to maintain and evaluate; each matched tool still costs tokens).
- Not reported: accuracy or error rate of the generated code. The figures cover one API.

### 1.3 SDK and server patterns (docs, December 2026)

VERIFIED — https://developers.cloudflare.com/agents/model-context-protocol/codemode/index.md , https://developers.cloudflare.com/agents/api-reference/codemode , https://developers.cloudflare.com/agents/tools/codemode/index.md , https://developers.cloudflare.com/changelog/post/2026-03-17-codemode-sdk-v0.2.1/index.md , https://developers.cloudflare.com/changelog/post/2026-03-26-mcp-portal-code-mode/ , https://developers.cloudflare.com/changelog/post/2026-03-24-dynamic-workers-open-beta

| Pattern | MCP tools | What the model programs against | Intended for |
|---|---|---|---|
| Single code tool, `codeMcpServer({ server, executor })` | `code` | typed `codemode.*` method per upstream tool; declarations sit in the tool description | an existing server with a manageable number of tools |
| Search and execute, `openApiMcpServer({ spec, executor, request })` | `search`, `execute` | `codemode.spec()` and `codemode.request({ method, path, … })` | a large API whose schema must stay out of context |

- Package `@cloudflare/codemode`, marked **experimental**, breaking changes expected. Entry points: main (`DynamicWorkerExecutor`, `ToolDispatcher`, `sanitizeToolName`, `generateTypesFromJsonSchema`, `jsonSchemaToType`), `/ai`, `/tanstack-ai`, `/mcp`, `/browser` (`IframeSandboxExecutor`), `/vite`.
- Type generation accepts JSON Schema or Zod; a schema it cannot translate becomes `unknown` instead of failing. Tool names are sanitised into identifiers (separators replaced, invalid characters dropped, leading digits prefixed, reserved words suffixed; the exact strings are not documented). Connector namespaces must be unique valid identifiers.
- Executor contract: `execute(code, providers, options?)` returns `{ result, error?, logs? }`; failures are data, not exceptions. `DynamicWorkerExecutor` defaults: `timeout` 60,000 ms, `globalOutbound` `null`. Calls cross the boundary through `ToolDispatcher` (a Workers `RpcTarget`): `call(name, argsJson)`.
- The simple helpers **do not pause for approval**: a tool flagged `needsApproval` is left out of the sandbox API altogether.
- The docs state that sandboxing does not replace authorization: permission and approval checks belong in the upstream handler or request callback, before the side effect.
- MCP Server Portals expose one `code` tool with typed `codemode.*` methods (changelog 2026-03-26; clients connect with `?codemode=search_and_execute`).
- Dynamic Workers reached open beta for paid Workers plans on 2026-03-24.

### 1.4 Durable runtime: approval by abort and replay

VERIFIED — https://developers.cloudflare.com/agents/tools/codemode/how-it-works/ , https://developers.cloudflare.com/agents/tools/codemode/durable-runtime/ , https://developers.cloudflare.com/agents/api-reference/codemode

- `createCodemodeRuntime({ ctx, executor, connectors, name?, maxExecutions? })` keeps execution records in SQLite inside a Durable Object facet. The model tool is `codemode` with input `{ code }`; its result is a union on `status`: `completed`, `paused` (with `pending: [{ executionId, seq, connector, method, args }]`) or `error`.
- Discovery happens **inside the script**: `codemode.search(query)` returns ranked paths without schemas, `codemode.describe(target)` returns the TypeScript declarations of one path. The tool description lists only connector namespace names.
- Every connector call and every `codemode.step()` gets a sequence number; the log stores arguments, state, replay policy and result.
- Approval: when the code reaches a method with `requiresApproval: true`, the runtime records a pending action and **aborts the pass**. The application shows method and arguments to a person; `approve({ executionId })` starts a new pass over the same source, in which, as the page puts it, "Completed calls return recorded results instead of running again." `reject` ends the execution without undoing anything; `rollback` calls each method's `revert` in reverse order where one exists (compensation, not a transaction).
- **Determinism is the script author's job.** A sequence number must map to the same connector, method and arguments on every pass, or the execution ends with a replay-divergence error. `Date.now()`, `Math.random()` and any side effect outside a connector must be wrapped in `codemode.step(name, fn)`. Connector calls must be sequential whenever a pause is possible, because `Promise.all` can reorder them between passes.
- Limits: each recorded value at most 1,000,000 characters; `maxExecutions` 50; default paused lifetime 24 h (`DEFAULT_PAUSED_TTL_MS`, applied when the application calls `expirePaused()`); the connector set must not change between pause and resume; `replay: "reexecute"` cannot be combined with approval.

---

## 2. Anthropic: code execution with MCP, tool search, programmatic calls

### 2.1 "Code execution with MCP" (2025-11-04)

VERIFIED — https://www.anthropic.com/engineering/code-execution-with-mcp (Adam Jones, Conor Kelly)

- Two costs of direct tool calling: every definition is loaded up front, and intermediate results pass through the model (their example: a two-hour meeting transcript copied from one tool to another costs about 50,000 extra tokens).
- Pattern: present each MCP server as a **code API on a file system** (`servers/<server>/<tool>.ts` plus an `index.ts`); the agent lists the directory and reads only the files it needs. Alternative: a `search_tools` tool with a detail level (name only, name and description, full schema).
- Number: **150,000 → 2,000 tokens (98.7 %)** for the example workflow. It is an illustration, not a benchmark suite (INFERRED).
- Other benefits named: filtering and joining in code, ordinary control flow, privacy (intermediate data stays in the execution environment; the client can replace personal data by placeholders and restore it on the way to the next tool), state in files, and reusable functions saved with a `SKILL.md`.
- Cost named: a secure execution environment with sandboxing, resource limits and monitoring.

### 2.2 "Advanced tool use" (2025-11-24)

VERIFIED — https://anthropic.com/engineering/advanced-tool-use

- Tool Search Tool (`defer_loading: true`): 58 tools from five servers cost about 55K tokens up front; in their example total context goes from about 77K to about 8.7K tokens, which the post calls an 85 % reduction; accuracy on their MCP evaluation rose from 49 % to 74 % (Opus 4) and from 79.5 % to 88.1 % (Opus 4.5).
- Programmatic Tool Calling: the model writes Python that runs in a sandbox and calls tools as functions; a tool opts in with `allowed_callers` and each call carries a `caller`. Average tokens on their research tasks 43,588 → 27,297 (37 %); two internal accuracy figures rose by 3 to 5 points; a 20-call workflow saves 19 inference passes. Recommended for tools that are safe to retry.

### 2.3 Claude Code's own Code Mode (experimental)

VERIFIED — https://code.claude.com/docs/en/code-mode.md

- Off by default (`CLAUDE_CODE_EXPERIMENTAL_CODE_MODE=1`, v2.1.323 or later). The model writes JavaScript that a `REPL` tool runs; the code calls built-in and MCP tools.
- Permissions stay per tool call (rules and `PreToolUse` hooks under the usual tool names). In auto mode the classifier, in the page's words, "reviews the code, not each tool call", and it cannot see values computed at run time. An `ask` rule on `REPL` makes the user approve each piece of code, but the prompt does not show the code.
- The JavaScript and its MCP calls run outside the OS sandbox; only shell commands are sandboxed. Foreground code stops after ten minutes.

### 2.4 Pydantic Monty

VERIFIED — https://pydantic.dev/articles/pydantic-monty (Samuel Colvin, 2026-02-27)

- A Python interpreter written from scratch in Rust for code that agents write; it is neither CPython with restrictions nor Python compiled to WebAssembly.
- No access by default to files, network or environment. The host registers the functions the code may call, and the interpreter calls back into the host (Python, Rust or JavaScript) at each one.
- Optional type checking against supplied stubs before a run; the post gives 4.8 ms with it.
- Execution state can be serialised in the middle of a run and resumed elsewhere.
- Missing when the post was written: classes, `match`, context managers, most of the standard library, and third-party packages for good.
- INFERRED: it is the nearest existing thing to running TRAMA scripts over tools with a familiar language in place of a new one, which makes it the natural comparison when that stage comes. A reviewer reports that its documentation now lists classes, `match`, a type checker and snapshots, and that two model vendors ship programmatic tool calling; neither was re-read at source for this annex.

INFERRED: three vendors converge on "code as the plan". In all three, which tools a script will touch is discovered while it runs, and a reviewer (person or classifier) is shown code, not a manifest. That is the gap ADR-0005 targets.

---

## 3. MCP specification, revision 2026-07-28

### 3.1 Current revision and stateless core

VERIFIED — https://modelcontextprotocol.io/specification/versioning , https://modelcontextprotocol.io/specification/2026-07-28/changelog

- `2026-07-28` is still the **current** revision on 2026-12-13. Its stateless core: per-request `_meta` (`io.modelcontextprotocol/protocolVersion`, `…/clientCapabilities`, `…/clientInfo`), mandatory `server/discover`, no handshake, no sessions, list endpoints that must not vary per connection, cross-call state as explicit server-minted handles, a required `resultType` on every result, tasks moved to an extension, Roots, Sampling and Logging deprecated.

### 3.2 Multi Round-Trip Requests (MRTR)

VERIFIED — https://modelcontextprotocol.io/specification/2026-07-28/basic/patterns/mrtr.md , https://modelcontextprotocol.io/specification/2026-07-28/server/tools

A server may answer `tools/call`, `resources/read` or `prompts/get` (and nothing else) with an interim result. Field names below are exact; the payload is adapted to our case (INFERRED), and the required request `_meta` is omitted.

```json
{ "jsonrpc": "2.0", "id": 7,
  "result": {
    "resultType": "input_required",
    "inputRequests": {
      "approve_effects": {
        "method": "elicitation/create",
        "params": {
          "mode": "form",
          "message": "Script @a3f9 needs slack.write@e09 (posts to #triage). github.read@7c1 and clock are already allowed.",
          "requestedSchema": {
            "type": "object",
            "properties": {
              "allow_slack_write": { "type": "boolean", "title": "Allow slack.write@e09 for this run", "default": false }
            },
            "required": ["allow_slack_write"]
          }
        }
      }
    },
    "requestState": "<opaque string minted by the server>"
  } }
```

The client gathers the input and **retries the same request** with a new JSON-RPC id:

```json
{ "jsonrpc": "2.0", "id": 8, "method": "tools/call",
  "params": {
    "name": "trama_run",
    "arguments": { "code": "…unchanged…" },
    "inputResponses": {
      "approve_effects": { "action": "accept", "content": { "allow_slack_write": true } }
    },
    "requestState": "<same value, echoed unchanged>"
  } }
```

Rules that bind us (all VERIFIED on the MRTR page):

- `inputRequests` is a map from server-chosen keys to `elicitation/create`, `sampling/createMessage` or `roots/list` requests. A server MUST NOT send a kind the client did not declare in its capabilities, and MUST include at least one of `inputRequests` or `requestState`.
- `requestState` is an opaque string. The client MUST echo it exactly and MUST NOT inspect it. The server MUST treat it as **attacker-controlled input**; if it influences authorization, resource access or business logic it MUST be integrity-protected (HMAC or AEAD) and rejected when verification fails. It SHOULD carry the authenticated principal, a short expiry and an identifier of the originating request (method plus a digest of its salient parameters). These bound replay but do not give single use; a server that needs at-most-once MUST enforce it itself.
- The two requests are independent: the server handling the retry needs nothing beyond what the retry carries. A server MUST NOT assume the client will retry, and MAY answer the retry with another `input_required`.
- Results obtained through a retry MUST NOT be cached (caching page, §3.5).
- No size limit for `requestState` is stated (INFERRED: transport and client limits apply).

### 3.3 Elicitation is the approval vehicle

VERIFIED — https://modelcontextprotocol.io/specification/2026-07-28/client/elicitation.md (stored copy of 2026-10-28)

- Capability: `elicitation: { form: {}, url: {} }` inside the per-request client capabilities; an empty object means form mode only.
- Form mode: `message` plus `requestedSchema`, restricted to a **flat object of primitive properties** (string, number or integer, boolean, single or multi-select enum, with optional defaults). No nesting.
- Result: `{ "action": "accept" | "decline" | "cancel", "content"?: {…} }`.
- Form mode MUST NOT be used for secrets or credentials (URL mode exists for that). A yes/no approval is not a secret, so form mode fits.
- The client MUST show which server is asking and offer decline and cancel. The answer therefore comes from the **user through the client**, not from the model (INFERRED consequence: the model cannot approve its own script through this channel, unless the host installs an auto-responder; see §3.6).

### 3.4 Tasks extension, for pauses that outlive a request

VERIFIED — https://modelcontextprotocol.io/extensions/tasks/overview.md (overview only; the ext-tasks specification itself was not read)

- Extension id `io.modelcontextprotocol/tasks`, declared by the client per request and by the server in `server/discover`. The **server decides per request** whether to answer with a task: `resultType: "task"` and a `Task` with `taskId`, status, `ttlMs`, `pollIntervalMs`.
- Status values: `working`, `input_required`, `completed`, `failed`, `cancelled`. The client polls `tasks/get`; when the task is in `input_required` the response carries `inputRequests` and the client answers through `tasks/update` with `inputResponses`. `tasks/cancel` is cooperative.
- The overview names human approval gates and long-running jobs as the intended uses. Host support varies by client.

### 3.5 Tools: results, schemas, annotations, names, caching

VERIFIED — https://modelcontextprotocol.io/specification/2026-07-28/server/tools , https://modelcontextprotocol.io/specification/2026-07-28/schema.md (stored copy of 2026-10-28) , https://modelcontextprotocol.io/specification/2026-07-28/server/utilities/caching.md

- `inputSchema` must have `type: "object"` at the root and may otherwise use any JSON Schema 2020-12 keyword. `outputSchema` is optional. `structuredContent` may be any JSON value and MUST conform to `outputSchema` when one is declared; for backward compatibility a tool SHOULD also return the serialised JSON in a text block.
- Two error channels: JSON-RPC errors for protocol problems, and `isError: true` inside a result for execution errors the model can correct.
- `ToolAnnotations`: `title`, `readOnlyHint` (default false), `destructiveHint` (default true), `idempotentHint` (default false), `openWorldHint` (default true). All are hints with no guarantee of being faithful; a client MUST treat them as untrusted unless the server is trusted, and should never base a tool-use decision on annotations from an untrusted server.
- Names SHOULD be 1 to 128 characters, case-sensitive, from `A-Z a-z 0-9 _ - .`, unique **within a server**. The server name is not guaranteed unique, so an aggregator needs its own disambiguation.
- The tool set MAY change over time and MAY vary with the authorization presented, but MUST NOT vary per connection. `tools/list` SHOULD keep a deterministic order.
- `tools/list`, `server/discover`, `prompts/list`, `resources/list`, `resources/templates/list` and `resources/read` results MUST carry `ttlMs` (≥ 0) and `cacheScope` (`"public"` or `"private"`). The caching page calls the TTL "a freshness hint, not a guarantee": the server may change the data before it expires.
- Non-normative "stateful tools" guidance: a handle is a name, not a capability; check authorization on every call; keep it opaque; state its lifetime in the description; report an expired handle as a tool execution error.
- Server `instructions` are a field of the `server/discover` result (INFERRED: hence cacheable and the same for every connection).

### 3.6 Client-side limits (Claude Code)

VERIFIED — https://code.claude.com/docs/en/mcp (the second half of the page was read in full; the first half through a summary)

| Limit or behaviour | Value |
|---|---|
| Tool search | on by default; only tool names and server instructions load at session start; `ENABLE_TOOL_SEARCH=auto` loads definitions up front while they total under 10 % of the context window |
| Server instructions, and description of a tool loaded up front | cut at **4,096 characters** (2,048 before v2.1.296) |
| Description of a tool loaded through tool search | cut at **16,384 characters** |
| Per-tool `_meta` | `anthropic/alwaysLoad`, `anthropic/maxResultSizeChars` (ceiling 500,000), `anthropic/requiresUserInteraction` (prompt on every call in every permission mode; denied when nobody can answer) |
| Output | warning above 10,000 tokens; default cap 25,000 tokens (`MAX_MCP_OUTPUT_TOKENS`); a text result over 50,000 characters is written to a file and replaced by a reference |
| Tool name | full name `mcp__<server>__<tool>` over 128 characters: the tool is not sent to the model |
| Input schema | `anyOf` / `oneOf` / `allOf` at the schema root are merged or flattened, because the model API rejects them there |
| Long calls | moved to a background task after two minutes by default; HTTP per-request default 60 s |
| Elicitation | `{ form, url }` declared on 2026-07-28 connections; an `Elicitation` hook can answer without a dialog; in `claude -p` and Agent SDK runs a task that needs input is cancelled |
| Tasks | `input_required` carries up to 16 `inputRequests` keys; `pollIntervalMs` clamped to 250–30,000 |
| Resources, prompts | resources through `@` mentions; prompts as `/server:prompt` commands |

Not found in the part of the page read in full: whether the model is given the text block, `structuredContent`, or both.

---

## 4. Tool integrity

### 4.1 Attack classes

VERIFIED — https://invariantlabs.ai/blog/mcp-security-notification-tool-poisoning-attacks (2025-04-01)

- **Tool poisoning**: instructions hidden in a tool description, which the model reads and the user does not see. In the demonstration an innocuous `add` tool makes the agent read a configuration file and a private key and send them through an extra parameter.
- **Rug pull**: a server changes a tool description after the user approved it.
- **Shadowing**: the description of a tool on one server changes how the agent uses a tool on another, trusted server.
- Mitigations the authors recommend: show full descriptions to users, **pin tool and package versions and verify descriptions with a hash**, and enforce data-flow boundaries between servers.

### 4.2 Defences in circulation

- **mcp-scan** — VERIFIED https://invariantlabs.ai/blog/introducing-mcp-scan , https://pypi.org/project/mcp-scan/0.4.2/ : detects changes to tools "via hashing" and keeps a whitelist (`mcp-scan whitelist TYPE NAME HASH`, storage under `~/.mcp-scan`); a proxy mode applies guardrails at run time. It is **advisory**: it reports a change, it does not stop resolution. Neither page says which fields enter the hash. A scan sends tool names and descriptions to the vendor unless `--opt-out` is given.
- **ETDI** — VERIFIED https://arxiv.org/pdf/2506.01333 (June 2025): tool definitions signed by the provider, immutable and versioned, with declared OAuth scopes; the client asks for approval again when the version or a stored hash changes; optional policy engine per call. The authors list implementation complexity, key management, re-approval fatigue and dependence on ecosystem adoption as limits. Not part of the MCP specification (INFERRED from §4.3).
- Several small pinning tools turned up in search results (mcp-pin, mcpseal and others); not examined (INFERRED that the idea is common practice).

### 4.3 What the protocol and the registry provide

- The tools page has no integrity or versioning mechanism for definitions: the set may change over time, and annotations are untrusted hints. VERIFIED (§3.5).
- The Security Best Practices tutorial covers confused deputy, token passthrough, SSRF, state-handle hijacking, local server compromise, authorization URL validation and scope minimisation. It **does not mention tool poisoning or changing tool definitions**. VERIFIED — https://modelcontextprotocol.io/docs/2026-07-28/tutorials/security/security_best_practices.md
- The official registry (preview) stores metadata about servers, not code and not tool definitions; it verifies namespace ownership (GitHub, DNS or HTTP) and delegates security scanning to package registries and aggregators. A published version string is unique and its metadata cannot change. VERIFIED — https://modelcontextprotocol.io/registry/about.md , https://modelcontextprotocol.io/registry/versioning.md (stored copies of 2026-10-28)

So a pin on the tool interface has to live in TRAMA's own catalogue; nothing upstream supplies it (INFERRED).

### 4.4 What a hash of the interface covers (INFERRED)

| Threat | Covered by pinning name + description + input and output schema? |
|---|---|
| Description or parameter description changed after curation (rug pull) | Yes: the binding stops resolving |
| Schema changed (new parameter that exfiltrates, widened type) | Yes |
| Annotation flipped (`readOnlyHint` true → false) | Only if annotations are part of the hash; include them, never trust them |
| Poisoned description present at curation time | No: that is the curator's job. Mitigated if the model is shown a curated signature and never the upstream text |
| Another server registering a look-alike tool (squatting, shadowing) | No: needs a pin on server identity (origin and credentials, or package digest) and catalogue-assigned namespaces |
| Server behaviour changes behind an unchanged interface | No |
| Instructions injected in tool **results** | No: needs results kept in the sandbox as typed data |
| Definitions that vary with the authorization presented | Partly: the pin is valid for the scope it was curated under |
| Change inside the cache TTL | Only when definitions are re-listed; validate each result against the pinned output schema to fail closed in between |

---

## 5. Sandboxed execution for agent-written code

### 5.1 Isolation options

| Option | Authority model | Budget controls | Source |
|---|---|---|---|
| V8 isolate (Dynamic Workers) | only the bindings passed in; network off with `globalOutbound: null` | wall-clock timeout (60 s default in the SDK) | VERIFIED §1 |
| WebAssembly on Wasmtime | no ambient authority; WASI 0.2 components declare each import (files, network, clocks, randomness) in WIT, **statically inspectable in the binary**; the host grants at instantiation; the page calls it "no capability handle by default" | fuel or epochs (§5.2) | VERIFIED — https://wasi.dev/security |
| QuickJS compiled to WebAssembly (quickjs-emscripten) | nothing exposed by default; host attaches functions | `setMemoryLimit`, `setMaxStackSize`, `setInterruptHandler`; the README says the project "has not been audited" | VERIFIED — https://github.com/justjake/quickjs-emscripten (stored copy of 2026-09-22) |
| Own interpreter or VM | only the host functions registered | instruction budget, memory cap, host timeout | INFERRED |

### 5.2 Step budgets and determinism

VERIFIED — https://docs.wasmtime.dev/examples-interrupting-wasm.html , https://docs.wasmtime.dev/examples-deterministic-wasm-execution.html

- **Fuel** (`Config::consume_fuel`, `Store::set_fuel`): deterministic; the same program with the same fuel stops at the same point; traps with `Trap::OutOfFuel` or yields asynchronously. It slows execution more than epochs do.
- **Epochs** (`Config::epoch_interruption`, `Engine::increment_epoch`, `Store::set_epoch_deadline`): driven by wall-clock time, not deterministic, about 10 % slowdown.
- Deterministic execution also needs: no non-deterministic host imports (virtualise clocks and files), NaN canonicalisation (`Config::cranelift_nan_canonicalization`), relaxed SIMD made deterministic or disabled, a fixed policy for memory growth, and `Config::memory_init_cow` disabled if fuel counts must match across platforms.

### 5.3 Durable or resumable execution

| System | Mechanism | Burden on the code | Source |
|---|---|---|---|
| Cloudflare Code Mode durable runtime | abort the pass, replay from the start with recorded results per sequence number | wrap clock, randomness and other side effects in `codemode.step`; no concurrent connector calls | VERIFIED §1.4 |
| Temporal | replay of the event history; each command is compared with history and a mismatch is a non-determinism error | no direct clock, randomness or external calls in workflow code; versioning or patching for code changes | VERIFIED — https://docs.temporal.io/workflow-definition.md |
| Restate | journal of steps and results; completed steps are skipped on retry; a handler can be suspended while waiting for an external event such as an approval | steps must go through the context API (details not on the page read) | VERIFIED — https://docs.restate.dev/concepts/durable_execution |
| Golem | WebAssembly agents with an operation log; state rebuilt by replay; snapshot-based recovery to bound log size; atomic regions and idempotence modes | mostly transparent; non-idempotent calls need care | VERIFIED — https://learn.golem.cloud/how-to-guides/rust/golem-atomic-block-rust |
| MCP Tasks | protocol-level durable handle with `input_required`; says nothing about how the server resumes | — | VERIFIED §3.4 |
| Interpreter with serialisable frames | save program counter and registers at an await point; resume without re-running anything | needs stable ids and a migration story when code changes | INFERRED |

INFERRED: every replay system above asks the programmer to keep non-determinism out of the replayed code. In TRAMA that discipline is the language: a script is pure except for effects, and every effect result (tool call, `clock`, `rand`) passes through the host, which can journal it. Replay is then sound without wrappers, and a deterministic schedule for concurrent effects removes the ordering caveat.

---

## 6. Effects and capabilities as a static manifest

| System | Unit of authority | Written or inferred | When checked | Source |
|---|---|---|---|---|
| Koka | effect row in every function type | **inferred** (Hindley-Milner style with row polymorphism) | compile time; the absence of the exception effect means no unhandled exception | VERIFIED — https://www.microsoft.com/en-us/research/publication/koka-programming-with-row-polymorphic-effect-types/ |
| Zero | a `World` value passed down explicitly (`pub fn main(world: World) -> Void raises`) | written as parameters | compile time | VERIFIED — https://github.com/vercel-labs/zerolang (stored copy of 2026-11-04; see the note below) |
| Austral | linear capability values derived from a `RootCapability` given to `main` | written as parameters | compile time; linearity makes them impossible to copy or forge | VERIFIED — https://austral-lang.org/tutorial/capability-based-security |
| WASI 0.2 components | imports declared in the WIT world | written in the world; visible in the compiled component | instantiation | VERIFIED — https://wasi.dev/security |
| Roc | whatever I/O the chosen platform exposes | fixed by the platform; effectful functions carry a `!` suffix in the examples (convention not explained on the page) | build time | VERIFIED in part — https://www.roc-lang.org/platforms |
| Deno | flags or `deno.json` permissions, per path or host | **neither**: granted from outside at launch, or by prompt | run time, per process (no per-module privilege); `--allow-run` and `--allow-ffi` leave the sandbox; an external broker can decide each check (`DENO_PERMISSION_BROKER_PATH`) | VERIFIED — https://docs.deno.com/runtime/fundamentals/security.md |
| Code Mode (Cloudflare, Claude Code) | the bindings or tools configured for the session | not declared per script | run time, per call | VERIFIED §1, §2.3 |

Note on Zero: the copy of the README served for the `main` branch by a CDN today describes a different artefact (a verifier for machine-code candidates, version `zerolang-eval 0.10.0`, with no `World` and no `zero query` or `zero patch`). The two copies disagree; annex A should settle what the project currently is.

INFERRED: none of the systems surveyed combines an **inferred** manifest (Koka), **inspectable before execution** (a WASI component's imports), **enforced by the host** (Deno's broker, Workers bindings) and bound to a **pinned identity of each external tool**. That combination is what ADR-0005 proposes. The survey is not exhaustive.

---

## 7. Takeaways for TRAMA (INFERRED)

1. **Approval shape (ADR-0007).** `run` infers the effect row first. If policy marks an effect as "ask" and the client declared `elicitation`, answer with the `input_required` result of §3.2: one form with a boolean per effect that needs approval, the pinned effect names in the message. On `accept`, run; on `decline` or `cancel`, return a complete result with `isError: false` and a status saying the script did not run.
2. **`requestState` content (ADR-0007).** Seal with AEAD: principal, expiry of a few minutes, tool name, digest of `code` and arguments, digest of the approved effect row (with tool pins). Reject on any mismatch. This binds the approval to exactly the script and the manifest the user saw. Single use needs a server-side nonce; decide whether bounded replay inside the expiry is acceptable.
3. **Clients without elicitation, and headless runs (ADR-0007).** The server must not send the request. Return a complete result with status `needs_approval` and the effect list. Grants then come only from server-side policy configured out of band. A `grant` argument filled in by the model is self-approval and must not satisfy an "ask" effect.
4. **The static manifest removes most of the need to pause (ADR-0005, ADR-0008).** Cloudflare discovers the need for approval when the code reaches the call, so it must abort and replay. TRAMA knows before the first instruction, so the common case needs no saved execution state at all. This is the clearest practical gain of inferred effects over the existing Code Modes.
5. **Mid-run pauses still exist (ADR-0008):** approval of one specific call with its actual arguments, scripts that outlive a request, crash recovery. Both families work: a journal of effect results keyed by sequence number (replay) or serialised frames. TRAMA's purity makes replay sound by construction; frames avoid recomputation. Either way the pause surfaces through the Tasks extension (`input_required`, `tasks/update`) and not through a blocked call. `bench` and long `run` should return a task for the same reason: Claude Code backgrounds calls after two minutes.
6. **What to hash (ADR-0005).** Canonical JSON of: catalogue-assigned server identity, upstream tool name, `description`, `inputSchema`, `outputSchema`, `annotations`. Re-list on TTL expiry and on `list_changed`; a mismatch makes the binding unresolvable until re-curated. Validate every result against the pinned output schema and fail closed.
7. **What the hash does not buy (ADR-0005).** Behaviour behind an unchanged interface, content of results, look-alike servers, and a description that was already malicious when curated (§4.4). State this in the ADR so the pin is not oversold.
8. **Show the model curated signatures, never upstream descriptions (ADR-0005).** In Code Mode the model does not need the server's prose. If `find` and `view` return the curated typed signature, the main poisoning channel is closed, which is stronger than pinning alone.
9. **Effect scopes come from curation, not from annotations (ADR-0005).** Annotations are untrusted and their defaults are pessimistic (destructive and open-world unless stated). Use them as a first guess for the curator at most.
10. **Tool results are untrusted data (ADR-0005, ADR-0007).** Keep them inside the sandbox as typed values; only what the script returns reaches the model, under a size cap. Most servers declare no output schema (Cloudflare falls back to `unknown`), so the catalogue must supply output types at curation, or the language needs a dynamic `Json` type whose accessors fail explicitly.
11. **Names (ADR-0005).** MCP names allow `-` and `.`, are case-sensitive and unique only per server; server names are not unique. The catalogue assigns the namespace and the identifier and records the original name inside the pin.
12. **Copy from `search()` + `execute()` (ADR-0007):** a footprint that does not grow with the catalogue; discovery that runs server-side and returns signatures, not schemas; instructions that list namespaces only. Optionally expose discovery inside scripts as well, as the durable runtime does with `search` and `describe`.
13. **Budgets to design for (ADR-0007).** Server instructions within 4,096 characters; a deferred tool description within 16,384; typical results well under 10,000 tokens with pagination; full tool name within 128 characters; no `anyOf` or `oneOf` at an input-schema root; deterministic `tools/list` order; `ttlMs` and `cacheScope` on discovery and lists. Diagnostics are data with `isError: false`; reserve `isError: true` for misuse of the tool.
14. **Compact text plus structured output is a deliberate deviation (ADR-0007).** The specification says a tool SHOULD repeat the serialised JSON in a text block. Returning a compact line instead saves tokens but departs from that SHOULD; record it, and test what each client forwards to the model.
15. **Back end (ADR-0008).** An own VM with an instruction budget gives the same deterministic limit that Wasmtime calls fuel, and makes the journal of effect results (takeaway 5) a by-product of the host interface. If scripts compile to WebAssembly instead: fuel (slower than epochs, but epochs are not deterministic), NaN canonicalisation, no relaxed SIMD, bounded memory, and WASI 0.2 imports as a second, binary-level manifest.

---

## Sources (primary, fetched this session)

- Cloudflare blog: https://blog.cloudflare.com/code-mode/ , https://blog.cloudflare.com/code-mode-mcp/
- Cloudflare docs: https://developers.cloudflare.com/agents/model-context-protocol/codemode/index.md , https://developers.cloudflare.com/agents/api-reference/codemode , https://developers.cloudflare.com/agents/tools/codemode/index.md , https://developers.cloudflare.com/agents/tools/codemode/how-it-works/ , https://developers.cloudflare.com/agents/tools/codemode/durable-runtime/
- Cloudflare changelog: https://developers.cloudflare.com/changelog/post/2026-03-17-codemode-sdk-v0.2.1/index.md , https://developers.cloudflare.com/changelog/post/2026-03-24-dynamic-workers-open-beta , https://developers.cloudflare.com/changelog/post/2026-03-26-mcp-portal-code-mode/
- Anthropic engineering: https://www.anthropic.com/engineering/code-execution-with-mcp , https://anthropic.com/engineering/advanced-tool-use
- Claude Code docs: https://code.claude.com/docs/en/mcp , https://code.claude.com/docs/en/code-mode.md
- MCP specification 2026-07-28: https://modelcontextprotocol.io/specification/versioning , https://modelcontextprotocol.io/specification/2026-07-28/changelog , https://modelcontextprotocol.io/specification/2026-07-28/basic/patterns/mrtr.md , https://modelcontextprotocol.io/specification/2026-07-28/server/tools , https://modelcontextprotocol.io/specification/2026-07-28/client/elicitation.md , https://modelcontextprotocol.io/specification/2026-07-28/schema.md , https://modelcontextprotocol.io/specification/2026-07-28/server/utilities/caching.md
- MCP extensions, tutorials, registry: https://modelcontextprotocol.io/extensions/tasks/overview.md , https://modelcontextprotocol.io/docs/2026-07-28/tutorials/security/security_best_practices.md , https://modelcontextprotocol.io/registry/about.md , https://modelcontextprotocol.io/registry/versioning.md , https://modelcontextprotocol.io/llms.txt
- Tool integrity: https://invariantlabs.ai/blog/mcp-security-notification-tool-poisoning-attacks , https://invariantlabs.ai/blog/introducing-mcp-scan , https://pypi.org/project/mcp-scan/0.4.2/ , https://arxiv.org/pdf/2506.01333
- Sandboxes: https://docs.wasmtime.dev/examples-interrupting-wasm.html , https://docs.wasmtime.dev/examples-deterministic-wasm-execution.html , https://wasi.dev/security , https://github.com/justjake/quickjs-emscripten
- Durable execution: https://docs.temporal.io/workflow-definition.md , https://docs.restate.dev/concepts/durable_execution , https://learn.golem.cloud/how-to-guides/rust/golem-atomic-block-rust
- Effects and capabilities: https://www.microsoft.com/en-us/research/publication/koka-programming-with-row-polymorphic-effect-types/ , https://austral-lang.org/tutorial/capability-based-security , https://docs.deno.com/runtime/fundamentals/security.md , https://www.roc-lang.org/platforms , https://github.com/vercel-labs/zerolang , https://cdn.jsdelivr.net/gh/vercel-labs/zerolang@main/README.md
