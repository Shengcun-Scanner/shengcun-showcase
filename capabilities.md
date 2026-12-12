# Capabilities

What Shengcun does today, taken from the private repository and measured on the
merged feature-branch tree. **195 per-language rules over 96 file suffixes**
across **43 language readers**, **96 secret patterns** with structural validators,
**82 command registrations** (53 top-level, including `live` with 16 phase
subcommands), **106 scanner modules**, **8 Rust crates**, and a rust-graph engine
with a nine-crate deep CST parser behind the rule paths that read facts.

Every number here is countable from the repository: `Rule("ID"` in
`shengcun/scanners/langs/*.py`, the length of `SECRET_PATTERNS` in
`shengcun/scanners/secrets*.py`, the parsed argparse tree, `scanners/*.py`, and
crate directories under `rust/` and `crates/` in rust-graph.

## Engine

- **One parse, every rule: rust-graph CST facts**
  100 of the 195 per-language rules are answered by the engine's decoded facts
  (calls, assignments, the names inside both) and the regex table refuses those
  ids, so no rule is parsed twice by two parsers that can disagree. The other 95
  are constructs the grammar does not model (asm mnemonics, COBOL, `unsafe {`),
  listed with their reason in `data/text_rules.json`;
  `tests/test_facts_ownership.py` asserts the two sets partition the language
  modules. The AST, taint, prompt-surface and blast-radius families read the same
  pass, and `shengcun_graph` builds the call graph they read;
  `docs/ENGINE-MIGRATION.md` is the map.

- **Pinned engine, checked doctor, mechanical sync**
  `shengcun/rust_graph.json` pins the engine version, source commit, fact dialect
  and binary hash; `scripts/sync_rust_graph.sh` builds, re-pins and pushes from a
  rust-graph post-commit hook. `shengcun doctor` fails when the resolved binary is
  older than the pin and warns when the dialect moved.

- **A real CST parser, not a regex tier: the nine deep crates**
  rust-graph's `crates/` split one parser into parts that build and test apart:
  `deep-abi` is the dependency-free contract shared by the rest; `deep-lex` is a
  context-sensitive, zero-copy lexer that hands out byte spans and never builds a
  `String`; `deep-tables` generates LALR(1) tables (FIRST/FOLLOW, itemsets,
  lookahead, conflict resolution, row-displacement compression) on std alone;
  `deep-grammars` writes the Python, JavaScript and TypeScript grammars in the
  `grammar!` DSL, `deep-rt` is the shared runtime, and `rust-graph-deep` is that
  DSL as a `proc_macro` without `syn`. `deep-bench` carries the 2x gate,
  `deep-conformance` scores the parser against real code and `deep-fuzz` mutates
  and shrinks inputs over span and round-trip invariants: the CST is measured, not
  trusted because it compiles.

## Static analysis

- **195 rules over 96 suffixes, one declarative rule shape**
  Each rule is data: id, matcher, severity, CWE, remediation and a benign sample
  the suite asserts must not fire. C, C++, C#, Java, Kotlin, Scala, Groovy, Ruby,
  PHP, Python, JavaScript, TypeScript, Go, Rust, Swift, Objective-C, Dart, Julia,
  Lua, R, Perl, PowerShell, MATLAB, Crystal, D, Zig, Nim, Pascal, VB, VB.NET,
  Delphi, COBOL, Fortran, Erlang, Elixir, Clojure, Haskell, OCaml, F#, Elm,
  Solidity, SQL, Awk, Tcl, shell and assembly produce the same finding record, so
  triage, SARIF export and reporting never care which grammar found the bug.

- **Python AST family, nine rules**
  `AST-001` through `AST-012` (no 004, 007 or 008): `shell=True`, `eval`/`exec`,
  unsafe deserialization, formatted SQL, `verify=False`, MD5/SHA1, `mktemp`,
  `assert` as an authorization check, and a socket bound to `0.0.0.0`. The
  fact pass places the call and the located line decides the keyword argument.

- **Interprocedural taint anchored at the sink**
  `TAINT-001` to `TAINT-004`: a finding lands on the call that reaches the shell,
  the database, `eval` or the filesystem, not on the entry symbol that mentions a
  name. A path with a sanitizer stays LOW and visible rather than disappearing.
  Anything the engine cannot prove is graded a candidate, never a confirmed hit.

- **Resolvers that know when a dangerous-looking call is not one**
  A shared pattern table over-reports unless each language's semantics settle the
  call: `child_process.py` accepts `exec(` as Node's only when the file did not
  define its own; `ruby_shell.py` separates argv `system` from the string form and
  `ruby_dispatch.py` proves a dispatcher is a lookup table; `rust_command.py`
  requires `std::process::Command` and `rust_ffi.py` checks a `transmute` against
  the symbol's signature; `jvm_exec.py` splits the two `Runtime.exec` overloads;
  `go_sql.py`, `sql_binding.py` and `sql_quoting.py` test whether a statement is
  bound or quoted, and `php_deser.py`/`php_shell.py` do the same for `unserialize`
  and command strings; `ssti.py` asks whether a template was compiled from a
  string a stranger can write.

- **Post-quantum readiness, six rules**
  `scanners/pqc.py` reports cryptography with an end date rather than a bug:
  `PQC-KEX-001` for ECDH, X25519 and finite-field DH, `PQC-RSA-ENC-001` for RSA
  encryption, `PQC-SIG-001` for RSA, ECDSA and Ed25519, `PQC-TLS-001` for TLS 1.2
  or older (no hybrid group), `PQC-DEPRECATED-001` for draft names (Kyber,
  Dilithium, SPHINCS+, Falcon) and `PQC-KEY-001` as a LOW key-rotation inventory.
  Every finding names its replacement (ML-KEM, ML-DSA or SLH-DSA); it reads 46
  code and config suffixes plus nginx, Caddy, HAProxy, Envoy, Traefik and Compose,
  skips AES/ChaCha20/SHA-2 (a longer key, not a migration) and stays silent on a
  file already carrying ML-KEM,
  ML-DSA or a hybrid group: that file is the destination, not a finding.

- **96 secret patterns with validators that reject look-alikes**
  Cloud keys, payment rails, CI tokens, SSH and PEM bodies, connection strings and
  JWTs (`secrets.py`, `secrets_extra_{cloud,cicd,payai,gaps,v2}.py`, the
  gitleaks-derived `secrets_gitleaks_port.py`), each with a structural check: a
  PEM header without a body is a constant, a database URL whose password repeats
  the user is a template default, the jwt.io sample is documentation. `secrets
  --stdin --json --redact` scans a pipe, never a disk.

- **From "looks like a key" to "is a live key, and where did it go"**
  `scanners/secret_verify.py` makes one read-only identity or balance call against
  the credential's own issuer and nowhere else, opt-in, so a finding can say live
  or revoked instead of only present. `scanners/provenance.py` runs the taint
  oracle with the secret literal as the source and reports where it reaches — an
  outbound call, a log line, an env write, an image, a query or a shell — so the
  response is scoped to the blast radius, not the file. `scanners/public_keys.py`
  keeps a key that is public by design out of the queue: documentation, not an
  incident.

- **IaC, CI/CD and supply chain from the same pass**
  Container and Compose (`IAC-*`) with the Linux capability catalogue and
  sensitive host-path bind mounts (`container_capabilities.py`,
  `container_host_paths.py`), Kubernetes workloads (`K8S-*`) and RBAC
  (`K8S-RBAC-001..004`), Terraform policy-as-code (`iac.py`, `IAC-TF-001..004`),
  GitHub Actions (`CICD-001..004`, `cicd_workflow.py`), manifest pinning,
  typo-squat candidates and dependency hygiene (`SUP-*`, `supply_chain.py`), and
  commit history (`git_history.py` enforces a blast-radius limit and refuses a
  credential entering the log). `sbom` writes CycloneDX and queries OSV; `scan
  --compliance soc2|pci|hipaa|cis` annotates the control each finding evidences.

- **Model weights, pickle payloads, PE and ELF binaries, legacy source**
  `pickle_inspector.py` disassembles a payload with `pickletools.genops` and never
  executes it; `model_weights.py` separates weights from a `REDUCE` payload; the
  `shengcun_pe` and `shengcun_elf` crates parse headers, sections, imports,
  entropy, segments and hardening flags into `BINARY-*` findings;
  `legacy_source.py` reads Delphi and VB6, which parse as neither C nor Python.

- **Web authentication and privilege surfaces**
  `scanners/web_auth.py` reports `WEB-COOKIE-MISSING-FLAGS`,
  `WEB-MFA-BYPASS-SURFACE` and `WEB-UNPROTECTED-API` — how a stolen cookie becomes
  a session, from source; `priv_esc.py` reports `PRIV-ESC-SUID`,
  `PRIV-ESC-UNQUOTED-SERVICE` and `PRIV-ESC-WEAK-PERMS`; `network_opsec.py` reads
  Nginx, Caddy and HAProxy configuration for `NET-*` exposure.

- **Agent and MCP surfaces**
  `MCP-001..005` covers a raw shell registered as a server, a literal credential
  in an `env` block, a root-path mount, a tool description that instructs the
  model, and a remote endpoint over plaintext HTTP. `AGT-005` flags an
  interpolated value inside prompt text and grades it by where the value came
  from. `scanners/agent_opsec.py` is the wider audit of the same surface: MCP
  configuration, agent prompts, environment blocks and privilege escalations an
  agent can reach.

- **Prose is not code, and a template is not a sink**
  The lexer does not skip comments, so `eval()` inside a docstring arrives as a
  call fact with a line number. `scanners/noncode.py` classifies code versus prose
  per line and drops a call that is a comment, and `prose_data.py` keeps a
  documentation table out of the parser. `dom_markup.py` proves every value in an
  `innerHTML` template is a literal `const` or the `.map` parameter, and
  `dom_detached.py` drops an assignment landing in an inert `<template>` or an
  element never appended to a live tree.

- **Defect classes that survive translation, and behaviour that does not need it**
  `scanners/sast.py` grades classes by attacker capability, not reputation:
  `TPL-FOREIGN-EVAL`, `XML-ENTITY-ESCAPE`, `DESER-UNTRUSTED-LOAD`,
  `ARCHIVE-PATH-BREAKOUT`, `NAV-EXTERNAL-TARGET`, `TOKEN-SIG-BYPASS`,
  `COMPARE-TIMING-LEAK`, `HTTP-CLIENT-REBOUND`, `CIPHER-BLOCK-PATTERN`,
  `RNG-WEAK-MATERIAL`, `TEMPFILE-NAME-RACE`, `FRAME-DEBUG-EXPOSED` — each from a
  public spec. `scanners/malware_behaviour.py` goes the other way: fold byte
  arrays, concatenation, base64 and hex first, then match a whole behaviour shape,
  so `MAL-001..003` fire on obfuscated PHP, C, C#, C++ or Rust without matching
  real tooling.

- **Repository traps a reviewer's eye slides off**
  `scanners/repo_traps.py` scores, rather than asserts, where review stops:
  `TRAP-UNICODE` (bidi controls, Trojan Source), `TRAP-NPM` (lifecycle scripts
  that download or eval), `TRAP-VSCODE` (`runOn: folderOpen`), `TRAP-MSBUILD` (a
  build event running a downloader), `TRAP-STRUCTURE` (too large or wide to
  review) and `TRAP-IOC` (a known-malicious hash). Per-indicator weights and three
  bands keep a weak signal a LOW lead.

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
  `attest verify|baseline` signs the finding set with HMAC, Ed25519 or ML-DSA-65
  (FIPS 204, via the `shengcun_pqc` crate) and proves a baseline edit; `lifecycle migrate|report` reports new, carried, fixed and
  regressed findings with median and p90 MTTR; `blast-radius` follows a committed
  secret to the capability it grants and prints `file-local` scope when no graph
  is available; `suppressions` refuses a dated entry without a reason and makes a
  lapsed one fire again as `SUPPRESSION-EXPIRED`.

- **Signatures and key establishment that outlive RSA**
  `shengcun_pqc` is the eighth Rust crate: ML-DSA-65 (FIPS 204) signs a report
  or a finding set, and ML-KEM-768 (FIPS 203) establishes a shared key, both from
  RustCrypto's `ml-dsa` and `ml-kem` under Apache-2.0/MIT. A report attestation
  carries the algorithm, the SHA-256 digest, the public key and the 3309-byte
  signature in hex, so a verifier needs nothing but the file and the binary;
  `pqc.seal` / `pqc.open_sealed` turn an ML-KEM secret into a keyed stream with
  HMAC-SHA256 and refuse a single flipped byte. The secret on disk is the
  32-byte (signing) or 64-byte (KEM) seed the standard derives its pair from, so
  a backup is one short hex line, and the Python package still has no crypto
  dependency of its own. Both crates carry the same warning their README does:
  pure Rust, test-vector checked, not yet independently audited.

- **Policy-as-code with enforced caps**
  `policy lint|test|explain` runs a bounded expression language over finding
  fields: comparisons, `matches` with `*` globs, `and`/`or`/`not`, parentheses and
  three predicates. Caps (200 rules, depth 16, 4 KB per expression) are hard
  errors at load time, and `explain` shows how one rule evaluated.

- **One comment per pull request, with a computed verdict**
  `pr-bot` turns a diff scan into a single comment, updated in place, with a
  verdict of `block`, `review` or `mergeable` computed from reachability plus
  severity, and names the one command that fixes the gate. `scripts/pr_fork.py`
  opens the fork-side pull request the same way.

## Dynamic testing

`live` runs the LIVE_ASSESSMENT_V1 phase machine with **26 subcommands** —
`init`, `status`, `complete`, `skip`, `hypothesis`, `verify`, `report`, `tools`,
`run-tool`, `history`, `rank`, `params`, `js`, `cors`, `graphql`, `spec`,
`jsecrets`, `redirect`, `takeover`, `kb`, `index`, `search`, `add`, `list`,
`topics` — under a `ScopePolicy`, a request budget and an audit log. Every
networked probe takes `--confirm-owned` and stays on the target host unless told
otherwise; the offline half touches the target not at all.

- **Assessment record and history**
  `live history` reads the Wayback CDX index for URLs an assessment would
  otherwise never see, with per-host caps so one noisy host cannot fill the map;
  `live index`, `search`, `add`, `list`, `topics` and `kb` are the local record
  of what was found, searched offline.
- **URL ranking as a worklist**
  `live rank` orders a discovered surface into the handful of URLs worth testing
  first. The class table is data (`shengcun/data/url_classes.json`), not code.
- **Bounded path and parameter discovery**
  `live params` mines which query parameters change the response under a hard
  `--max-requests` stop; `live discover` walks a bounded path wordlist
  (`data/api_paths.txt`) on an already-authorised host; `data/param_names.txt` is
  the parameter vocabulary both use.
- **API descriptions and embedded specs**
  `live spec` fetches an API's own description (OpenAPI/Swagger, versioned
  fallbacks included) under the assessment's rules and plans targets from what it
  claims.
- **GraphQL from both ends**
  `live graphql` asks an endpoint what it can do and who may do it, with
  introspection handled as its own answer; `live gqlops` recovers the operations a
  single-page app's own bundles already send.
- **CORS, open redirect, takeover and certificate truth**
  `live cors`, `live redirect`, `live takeover` and `live certs` answer one
  question each and require proof: a CNAME is suspicion, the provider's own error
  page is proof; `data/takeover_fingerprints.json` is that catalogue.
- **Source maps and JavaScript secrets**
  `live sourcemap` fetches a `.map` a production front end still serves and
  writes the recovered sources; `live jsecrets` grades secrets a bundle ships to
  the browser for what they are, since a bundle is public by definition.
- **Platform-specific surface**
  `live occ` finds a SAP Commerce OCC API and the base site it hides behind.
- **Endpoint and authorisation surface work**
  `endpoints` extracts hosts and `/api/...` paths from a page's JS bundles and
  probes their auth gate, staying on the target host unless
  `--include-cross-host` and sending no probe with `--no-probe`; `auth-diff`
  returns `enforced`, `identical`, `different`, `redirected`, `inconclusive` or
  `unreachable` per URL; `verbs` sends the read-only method set unless the verb
  is named and `--write` is set.
- **Protocol and token checks**
  `jwt` audits a token offline (algorithm, header injections, claims, optional
  weak-secret crack) and sends it nowhere; `ws` handshakes a socket with a
  foreign Origin and listens, sending a frame only with `--send`; `oob
  serve|payload|check` mints a token per parameter and reads back what called it,
  so a blind SSRF/XXE/RCE callback is proof rather than a suspicion.
- **Unauthenticated surface work**
  `cache-poison --fingerprint` lists the unkeyed inputs worth testing and sends
  nothing unless `--url` and `--confirm-owned` are both given.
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
  `hwjail check` report which confinement this host can actually provide
  (`shengcun_jail`, `shengcun_hwjail`, `shengcun_hwjail_mac`,
  `shengcun_hwjail_win`).

- **Streaming redaction, rule-reference generation and the C2 seed**
  `redacting-filter` rewrites credentials before they reach a file, a log or a
  chat message, using the same pattern set as the scanner, so there is one
  definition of "this is a credential" in the tool. `docs` generates the static
  HTML rule reference from the scanner registries and `docs --check` fails when
  the checked-in site is stale. `update-c2` refreshes the bundled C2 seed from
  public feeds and leaves the previous list untouched when every feed is
  unreachable.

## Where it came from

The tree behind this document merges 45 feature branches into one line. The
dynamic-testing section above is what those branches add: `live/spec.py`,
`live/graphql.py`, `live/gqlops.py`, `live/history.py`, `live/sourcemap.py`,
`live/cors.py`, `live/redirect.py`, `live/params.py`, `live/rank.py`,
`live/jsecrets.py`, `live/takeover.py`, `live/certs.py`, `live/occ.py`,
`live/discover.py`, their data tables (`api_paths.txt`, `param_names.txt`,
`takeover_fingerprints.json`, `url_classes.json`) and `scripts/pr_fork.py`. No
rule id, suffix or secret pattern was added by them: the growth is in what the
tool can ask a live target, and in the record that proves it asked within scope.

The post-quantum work came after that merge and is not taken from another tool:
`scanners/pqc.py` follows the taxonomy of `pqc-readiness-scanner`,
`Bearer/pqc-rules` and `csnp/cryptoscan` (which algorithm, which NIST category,
which replacement), while the deadlines it cites are NIST IR 8547 — deprecated
after 2030, disallowed after 2035. The crate wraps RustCrypto's `ml-dsa` 0.1.2
and `ml-kem` 0.3.4 rather than reimplementing either standard, and the only new
code is the hex container, the seed-based key layout and the report attestation
that carries a 3309-byte signature where an Ed25519 block used to hold 64 bytes.
