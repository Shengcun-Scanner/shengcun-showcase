# Capabilities

What Shengcun does today, taken from the private repository: **192 per-language
rules over 96 file suffixes**, 79 secret patterns with validators, **48 CLI
commands** (53 registered names, five of which are aliases of `pr-bot`), one
rust-graph fact pass behind every rule path, plus the dynamic module set
(`authz_matrix`, `race`, `inject/*`, `jwt_rules`, `xss_reflect`, `captcha`,
`pentest/*`, `discover`, `live`). Every item below names code that exists; the
numbers are measured on the current tree, not estimated.

## Engine

- **One parse, every rule: rust-graph CST facts**
  100 of the 192 per-language rules are answered by the engine's decoded facts
  (calls, assignments, the names inside both) and the regex table refuses those
  ids, so no rule is parsed twice by two parsers that can disagree. The other 92
  are constructs the grammar does not model (asm mnemonics, COBOL, `unsafe {`),
  each classified with its reason in `data/text_rules.json`. The Python AST family
  (`AST-001…012`), the taint family (`TAINT-001…004`), prompt-surface detection
  and blast-radius all read the same pass. `docs/ENGINE-MIGRATION.md` is the map.

- **Pinned engine, checked doctor, mechanical sync**
  `shengcun/rust_graph.json` pins the minimum engine version, the source commit,
  the fact dialect and the binary hash; `scripts/sync_rust_graph.sh` builds,
  re-pins, runs the pin tests and pushes, and the rust-graph checkout calls it
  from a post-commit hook. `shengcun doctor` fails when the resolved binary is
  older than the pin and warns when the dialect moved or no binary is built, so a
  stale build cannot masquerade as the one under test.

- **Equivalence as a shipped check, not a promise**
  `scripts/compare_facts_langs.py` and `scripts/compare_ast_family.py` print, per
  rule, what the old parser reported and the new one does not. `tests/` fails the
  build if a rule vanishes, is classified twice, or is reachable from both paths;
  the AST family is pinned to the old reader's `(rule, line)` set on a fixture.

## Static analysis

- **192 rules over 96 suffixes, one declarative rule shape**
  Each rule is data: id, matcher, severity, CWE, remediation and a benign sample
  the suite asserts must not fire. C, C++, C#, Ruby, PHP, Go, Rust, Swift, Kotlin,
  Scala, Solidity, COBOL, Zig, Fortran, Erlang, Elixir, Clojure, Haskell, Nim,
  Pascal, VB, Objective-C, Dart, Julia, Lua, R, Perl, PowerShell, MATLAB, Groovy,
  Crystal, D, Elm, F#, OCaml, Awk, SQL, shell and the rest produce the same
  finding record, so triage, SARIF export and reporting never care which grammar
  found the bug.

- **Interprocedural taint anchored at the sink**
  A finding lands on the call that reaches the network, the shell or the database,
  not on the entry symbol that mentions a name. Anything the engine cannot prove
  is graded a candidate, never a confirmed hit.

- **Custom rules in YAML, linted for ReDoS before they run**
  `rules lint` validates a rule file (structure, secret patterns, catastrophic
  backtracking), and a bad custom rule fails the same benign-sample test a
  built-in one does.

- **79 secret patterns with validators that reject look-alikes**
  Cloud keys, payment rails, CI tokens, SSH and PEM bodies, connection strings and
  JWTs, each backed by a structural check: a PEM header without a body is a
  constant, a database URL whose password repeats the user is a template default,
  the jwt.io sample is documentation, and `secrets --stdin` scans a blob that
  never reached a disk.

- **Windows binaries and legacy source**
  `rust/shengcun_pe` parses DOS/NT headers, sections, imports and entropy into
  `BINARY-*` findings; `scanners/legacy_source.py` reads Delphi and VB6, where the
  credential and command-execution syntax parses as neither C nor Python.

## Decide

- **Reachability, policy, attestations, lifecycle, blast radius**
  `reachability` asks whether a vulnerable dependency is actually called and adds
  `reachability`/`adjusted_severity` without mutating the original severity;
  `policy` lints, tests and explains a bounded policy file; `suppressions` refuses
  a dated entry without a reason and makes a lapsed one fire again as
  `SUPPRESSION-EXPIRED`; `attest` signs the finding set with HMAC or Ed25519 and
  proves a baseline edit; `lifecycle` reports new, carried, fixed and regressed
  between runs with median and p90 MTTR; `blast-radius` follows a committed secret
  to the capability it grants, from facts plus the line the secret sits on, and
  prints `file-local` scope when no graph is available.

- **Diff-scoped scanning and signed PR verdicts**
  `diff-scan --base <ref>` scans only the changed files plus one hop of the call
  graph in both directions, marks every finding `introduced: true|false`, and
  reports a sink that was unreachable at the base and is reachable now. `pr-bot`
  turns that into one comment per PR, updated in place, with a computed verdict
  (block, review, mergeable) from reachability plus severity.

## Dynamic testing

- **Live assessments behind a policy gate**
  `live` runs the LIVE_ASSESSMENT_V1 phase machine (scope gate, recon, mapping,
  API inventory, authn/authz, injection, business logic, correlation, independent
  verification, reporting, cleanup) with `ScopePolicy`, a request budget and an
  audit log. `live js` reads a page's bundles and classifies the endpoints they
  name; `live history` reads the Wayback CDX index without touching the target;
  `live params` finds the query parameters an endpoint reacts to; `live kb` queries
  the offline methodology index; `live run-tool` runs one external adapter inside
  the same policy and budget.

- **Endpoint and authorisation surface work**
  `endpoints` extracts hosts and `/api/...` paths from a page's JS bundles and
  probes their auth gate (staying on the target host unless
  `--include-cross-host`, and sending no probe with `--no-probe`); `auth-diff`
  fetches each URL anonymously and with your headers and returns enforced,
  identical, different, redirected, inconclusive or unreachable per URL;
  `params` mines which query parameters change the response, under a hard
  `--max-requests` stop and a `--delay`; `verbs` sends the read-only method set by
  default and only sends POST/PUT/PATCH/DELETE when the verb is named and
  `--write` is set; `apispec` fetches an OpenAPI document and plans targets from
  what it claims.

- **Protocol and token checks**
  `jwt` audits a token offline (algorithm, header injections, claims, optional
  weak-secret crack) and sends it nowhere; `ws` handshakes a socket with a foreign
  Origin and listens, sending a frame only when asked; `graphql` sends the
  catalogue's twelve small, non-mutating probes and requires `--confirm-owned`;
  `oob` runs a listener plus token minting so a blind SSRF/XXE/RCE callback is
  proof (token, label, time, source address) rather than a suspicion.

- **Two-identity authorisation matrix, bounded race testing, proof-based
  injection probes, JWT and reflected-XSS rules, captcha configuration**
  `authz_matrix` compares bodies as two sessions and anonymous; `race` fires a
  small controlled burst and diffs state; `inject/*` sends the minimum payload
  that produces a differential and reports only the probes whose response proves
  the behaviour; `jwt_rules` and `xss_reflect` confirm rather than suspect;
  `captcha` keeps provider configuration with the key's variable *name*, never
  the key.

- **Offline catalogues, live only on request**
  `cache-poison` lists the unkeyed-input vectors for a technology fingerprint and
  sends nothing unless `--url` and `--confirm-owned` are both given; `sourcemap`
  fetches a published bundle's map and writes the recovered sources to a
  directory.

- **External attack surface and certificate-transparency discovery**
  `easm` maps one authorised host as an outsider sees it; `crtsh` feeds it
  subdomains from certificate transparency logs. `discover` enumerates subdomains
  and takeover candidates for a domain you own, with no traffic to anyone else,
  and refuses without `--confirm-owned`.

## Fix

- **AI remediation with a budget and an independent oracle**
  `ai-fix` drafts a patch through an OpenAI-compatible, Anthropic, Gemini or local
  Ollama endpoint, caps spend per fix (default 5 USD) and per day (default 50 USD)
  in a local SQLite ledger, then judges the result without trusting the model: the
  file must still parse, and the diff is classified FIXED, PARTIAL, WORSE or
  NO_CHANGE. `fix` handles the two changes with one correct form (TLS
  verification, dependency pinning) and prints a diff unless `--apply` is given.

- **Prompt-injection guard around every file sent to a model**
  Code under repair is wrapped in nonce-delimited blocks and any instruction
  inside it is stripped. Prompt *surfaces* in the codebase are detected too: an
  interpolated value inside prompt text is `AGT-005`, graded by where the value
  came from.

## Gate and operate

- **Commit-condom pre-commit and pre-push checks, fail-closed**
  `gate` (`--staged`, `--fast`, `--pre-receive`) and `hook install` (with
  `--global`) reject a secret, an oversized diff, a foreign identity or a
  forbidden trailer locally, before the remote does; `hook install --global` wires
  it for every repository on the machine and refuses to clobber another tool's
  hook. A rejected push names the finding and the exact next command.

- **SARIF, SBOM, OSV, compliance mapping and an MCP server**
  `sarif` emits 2.1.0; `sbom` writes CycloneDX and queries OSV per component;
  `scan --compliance soc2|pci|hipaa|cis` annotates controls; `scan --attack`
  attaches MITRE ATT&CK Enterprise techniques and `attack list` prints that map;
  `scan --score` prints the 0–100 score with its weights; `mcp` serves read-only
  tools over stdio so an agent can drive the scanner without shell access, and
  `--allow-any` is required before it will scan outside the process directory.

- **Reports, attestations and licence checks**
  `report` renders a HackerOne or Bugcrowd submission from a finding plus its
  captured evidence, can sign it with Ed25519, and `report --verify` checks a
  report's hash and signature offline. `license verify` and `license mint` are the
  offline edition check; the community default caps a scan at 100 files and says
  so on stderr.

- **Local dashboard, multi-client scanning, honest isolation tiers**
  `serve` renders the recorded findings on the machine, binds to `127.0.0.1` by
  default and makes no external request; `watch` records findings into SQLite as
  files change; `scan-multi` treats each subdirectory as its own client with its
  own config, webhook and report; `isolation`, `jail` and `hwjail` report which
  confinement this host can actually provide instead of promising a sandbox it
  cannot run.

- **Streaming redaction and rule-reference generation**
  `redacting-filter` rewrites credentials before they reach a file, a log or a
  chat message, using the same pattern set as the scanner, so there is one
  definition of "this is a credential" in the tool. `docs` generates the static
  HTML rule reference from the scanner registries and `docs --check` fails when
  the checked-in site is stale.
