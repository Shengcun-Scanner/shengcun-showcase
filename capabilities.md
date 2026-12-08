# Capabilities

What Shengcun does today, taken from the private repository: **192 per-language
rules over 96 file suffixes** across **43 language readers**, **79 secret
patterns** with structural validators, **48 CLI commands** (53 registered names,
five of which are aliases of `pr-bot`), and one rust-graph fact pass behind every
rule path. Every item names code that exists; the numbers are measured here.

## Engine

- **One parse, every rule: rust-graph CST facts**
  100 of the 192 per-language rules are answered by the engine's decoded facts
  (calls, assignments, the names inside both) and the regex table refuses those
  ids, so no rule is parsed twice by two parsers that can disagree. The other 92
  are constructs the grammar does not model (asm mnemonics, COBOL, `unsafe {`),
  listed with their reason in `data/text_rules.json`. The Python AST family, the
  taint family, prompt-surface detection and blast-radius read the same pass;
  `docs/ENGINE-MIGRATION.md` is the map.

- **Pinned engine, checked doctor, mechanical sync**
  `shengcun/rust_graph.json` pins the minimum engine version, the source commit,
  the fact dialect and the binary hash; `scripts/sync_rust_graph.sh` builds,
  re-pins, runs the pin tests and pushes, and the rust-graph checkout calls it
  from a post-commit hook. `scripts/update_rust_graph.sh` builds the binary into
  the gitignored `bin/`. `shengcun doctor` fails when the resolved binary is older
  than the pin and warns when the dialect moved or no binary is built, so a stale
  build cannot masquerade as the one under test. `scripts/compare_facts_langs.py`
  and `tests/test_facts_ownership.py` print and enforce what each rule path
  reports, so equivalence is a check rather than a promise.

## Static analysis

- **192 rules over 96 suffixes, one declarative rule shape**
  Each rule is data: id, matcher, severity, CWE, remediation and a benign sample
  the suite asserts must not fire. C, C++, C#, Ruby, PHP, Go, Rust, Swift, Kotlin,
  Scala, Solidity, COBOL, Zig, Fortran, Erlang, Elixir, Clojure, Haskell, Nim,
  Pascal, VB, Objective-C, Dart, Julia, Lua, R, Perl, PowerShell, MATLAB, Groovy,
  Crystal, D, Elm, F#, OCaml, Awk, SQL and shell produce the same finding record,
  so triage, SARIF export and reporting never care which grammar found the bug.

- **Python AST family, nine rules**
  `AST-001` through `AST-012` (no 004, 007 or 008): `shell=True`, `eval`/`exec`,
  unsafe deserialization, formatted SQL, `verify=False`, MD5/SHA1, `mktemp`,
  `assert` as an authorization check, and a socket bound to `0.0.0.0`. The
  fact pass places the call; the located line decides the keyword argument,
  because the event grammar carries no literal values.

- **Interprocedural taint anchored at the sink**
  `TAINT-001` to `TAINT-004`: a finding lands on the call that reaches the shell,
  the database, `eval` or the filesystem, not on the entry symbol that mentions a
  name. A path with a sanitizer stays LOW and visible rather than disappearing.
  Anything the engine cannot prove is graded a candidate, never a confirmed hit.

- **79 secret patterns with validators that reject look-alikes**
  Cloud keys, payment rails, CI tokens, SSH and PEM bodies, connection strings and
  JWTs, each backed by a structural check: a PEM header without a body is a
  constant, a database URL whose password repeats the user is a template default,
  the jwt.io sample is documentation. `secrets --stdin --json --redact` scans a
  blob from a pipe that never reached a disk.

- **IaC, CI/CD and supply chain from the same pass**
  Container and Compose (`IAC-*`), Kubernetes workloads (`K8S-*`) and RBAC
  (`K8S-RBAC-001..004`), Terraform (`IAC-TF-001..004`), GitHub Actions
  (`CICD-001..004`), manifest pinning and typo-squat candidates (`SUP-*`).
  `sbom` writes CycloneDX and queries OSV; `scan --compliance soc2|pci|hipaa|cis`
  annotates the control each finding evidences.

- **Model weights, pickle payloads, PE binaries and legacy source**
  `scanners/pickle_inspector.py` disassembles a payload with `pickletools.genops`
  and never executes it; `scanners/model_weights.py` separates a weights file
  from a `REDUCE` payload; `rust/shengcun_pe` parses DOS/NT headers, sections,
  imports and entropy into `BINARY-*` findings; `scanners/legacy_source.py` reads
  Delphi and VB6, where the credential and command-execution syntax parses as
  neither C nor Python.

- **Web authentication and privilege surfaces**
  `scanners/web_auth.py` reports `WEB-COOKIE-MISSING-FLAGS`,
  `WEB-MFA-BYPASS-SURFACE` and `WEB-UNPROTECTED-API`: how a stolen cookie becomes
  a session, read from source. `scanners/priv_esc.py` reports `PRIV-ESC-SUID`,
  `PRIV-ESC-UNQUOTED-SERVICE` and `PRIV-ESC-WEAK-PERMS`.
  `scanners/network_opsec.py` reads Nginx, Caddy and HAProxy configuration for
  `NET-*` exposure.

- **Agent and MCP surfaces**
  `MCP-001..005` covers a raw shell registered as a server, a literal credential
  in an `env` block, a root-path mount, a tool description that instructs the
  model, and a remote endpoint over plaintext HTTP. `AGT-005` flags an
  interpolated value inside prompt text and grades it by where the value came
  from.

- **Custom rules in YAML, linted for ReDoS before they run**
  `rules lint` validates a rule file (structure, patterns, catastrophic
  backtracking), and a bad custom rule fails the same benign-sample test a
  built-in one does. Unknown fields and bad regexes are errors with a line number.

## Decide

- **Diff-scoped scanning**
  `diff-scan --base <ref>` scans only the changed files plus one hop of the call
  graph in both directions, marks every finding `introduced: true|false`, and
  reports a sink that was unreachable at the base and is reachable now. No graph
  means it still scans the changed files and says so on stderr.

- **Reachability, attestations, lifecycle, blast radius and suppressions**
  `reachability` asks whether a vulnerable dependency is called and adds
  `reachability`/`adjusted_severity` without mutating the original severity;
  `attest verify|baseline` signs the finding set with HMAC or Ed25519 and proves
  a baseline edit; `lifecycle migrate|report` reports new, carried, fixed and
  regressed findings with median and p90 MTTR; `blast-radius` follows a committed
  secret to the capability it grants and prints `file-local` scope when no graph
  is available; `suppressions` refuses a dated entry without a reason and makes a
  lapsed one fire again as `SUPPRESSION-EXPIRED`.

- **Policy-as-code with enforced caps**
  `policy lint|test|explain` runs a bounded expression language over finding
  fields: comparisons, `matches` with `*` globs, `and`/`or`/`not`, parentheses and
  three predicates. Caps (200 rules, depth 16, 4 KB per expression) are hard
  errors at load time, and `explain` shows how one rule evaluated.

- **One comment per pull request, with a computed verdict**
  `pr-bot` turns a diff scan into a single comment, updated in place, with a
  verdict of `block`, `review` or `mergeable` computed from reachability plus
  severity, and names the one command that fixes the gate.

## Dynamic testing

- **Live assessments behind a policy gate**
  `live` runs the LIVE_ASSESSMENT_V1 phase machine: `init`, `status`, `complete`,
  `skip`, `hypothesis`, `verify`, `report`, `tools`, `run-tool`, `history`,
  `rank`, `params`, `js` and `kb`, with a `ScopePolicy`, a request budget and an
  audit log. `live history` reads the Wayback CDX index and touches the target
  not at all; `live rank` orders the URLs an assessment already found by the bug
  class each one suggests.

- **Endpoint and authorisation surface work**
  `endpoints` extracts hosts and `/api/...` paths from a page's JS bundles and
  probes their auth gate, staying on the target host unless
  `--include-cross-host` and sending no probe with `--no-probe`; `auth-diff`
  returns `enforced`, `identical`, `different`, `redirected`, `inconclusive` or
  `unreachable` per URL; `params` mines which query parameters change the
  response under a hard `--max-requests` stop; `verbs` sends the read-only
  method set unless the verb is named and `--write` is set; `apispec` fetches an
  OpenAPI document and plans targets from what it claims.

- **Protocol and token checks**
  `jwt` audits a token offline (algorithm, header injections, claims, optional
  weak-secret crack) and sends it nowhere; `ws` handshakes a socket with a
  foreign Origin and listens, sending a frame only with `--send`; `graphql`
  sends twelve small, non-mutating probes and requires `--confirm-owned`; `oob
  serve|payload|check` mints a token per parameter and reads back what called it,
  so a blind SSRF/XXE/RCE callback is proof rather than a suspicion.

- **Unauthenticated surface work**
  `cache-poison --fingerprint` lists the unkeyed inputs worth testing and sends
  nothing unless `--url` and `--confirm-owned` are both given; `sourcemap <url>`
  fetches a published bundle's map and writes the recovered sources to `-o`;
  `discover <domain>` enumerates subdomains and takeover candidates for a domain
  you own, with no traffic to anyone else, and refuses without `--confirm-owned`.

- **External posture, ports, forms and marker probes**
  `easm <url>` maps one authorised host as an outsider sees it (exposed paths,
  CORS, TLS, headers, C2 seed match); `active-port <host> --authorized` probes
  the high-value port set and grabs banners; `url-audit <url>` reads HTML forms
  for cleartext actions, missing CSRF fields, password autocomplete and
  unrestricted uploads. `scanners/url_pentest.py` is the library half:
  `ScopeParser` (exact host, `*.wildcard`, CIDR), `FormExtractor`, `submit_form`
  and per-field markers, with active mode requiring `authorized=True`, every
  redirect re-checked against scope, and one pacer over every request.

## Fix

- **AI remediation with a budget and an independent oracle**
  `ai-fix` drafts a patch through an OpenAI-compatible, Anthropic, Gemini or local
  Ollama endpoint, caps spend per fix (default 5 USD) and per day (default 50 USD)
  in a local SQLite ledger (`--budget`, `--daily-cap`), then judges the result
  without trusting the model: the file must still parse, and the diff is
  classified FIXED, PARTIAL, WORSE or NO_CHANGE. `fix --apply` handles the two
  changes with one correct form (TLS verification, dependency pinning).

- **Prompt-injection guard around every file sent to a model**
  Code under repair is wrapped in nonce-delimited blocks and any instruction
  inside it is stripped and counted before a request leaves the machine.

## Gate and operate

- **Commit-condom pre-commit and pre-push checks, fail-closed**
  `gate` (`--staged`, `--fast`, `--pre-receive`) and `hook install --global`
  reject a credential, a commit over the size limits (`GATE-001`, `GATE-002`) or
  a basic AST finding locally, before a byte leaves the machine, and a rejected
  push names the finding and the next command. `--fast` is the hook-speed subset
  and finishes well under a second.

- **SARIF, SBOM, compliance mapping and an MCP server**
  `sarif` emits 2.1.0; `sbom` writes CycloneDX 1.5 and queries OSV per component;
  `scan --attack` attaches MITRE ATT&CK techniques and `attack list` prints that
  map; `scan --score` prints the 0-100 score with its weights; `mcp` serves
  read-only tools over stdio, and `--allow-any` is required before it will scan
  outside the process directory.

- **Reports and offline licence checks**
  `report --finding --evidence` renders a HackerOne or Bugcrowd submission, can
  sign it with Ed25519, and `report --verify` checks a report's hash and
  signature offline. `license verify` and `license mint` are the offline edition
  check; the community default caps a scan at 100 files and says so on stderr.

- **Local dashboard, multi-client scanning, honest isolation tiers**
  `serve` renders the recorded findings on the machine, binds to `127.0.0.1` by
  default and makes no external request; `watch` records findings into SQLite as
  files change; `scan-multi` treats each subdirectory as its own client with its
  own config, webhook and report; `isolation check`, `jail check` and
  `hwjail check` report which confinement this host can actually provide.

- **Streaming redaction, rule-reference generation and the C2 seed**
  `redacting-filter` rewrites credentials before they reach a file, a log or a
  chat message, using the same pattern set as the scanner, so there is one
  definition of "this is a credential" in the tool. `docs` generates the static
  HTML rule reference from the scanner registries and `docs --check` fails when
  the checked-in site is stale. `update-c2` refreshes the bundled C2 seed from
  public feeds and leaves the previous list untouched when every feed is
  unreachable.
