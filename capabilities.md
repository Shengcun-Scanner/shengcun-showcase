# Capabilities

What Shengcun does today, generated from the private repository: **192 per-language
rules over 96 file suffixes**, 79 secret patterns with validators, **32 CLI
subcommands**, one rust-graph fact pass behind every rule path, plus the dynamic
module set (`authz_matrix`, `race`, `inject/*`, `jwt_rules`, `xss_reflect`,
`captcha`, `pentest/*`, `discover`). Every item below names code that exists; the
numbers are measured, not estimated.

## Engine

- [ ] **One parse, every rule: rust-graph CST facts**
      100 of the 192 per-language rules are answered by the engine's decoded facts —
      calls, assignments, the names inside both — and the regex table refuses those
      ids, so no rule is parsed twice by two parsers that can disagree. The other 92
      are constructs the grammar does not model (asm mnemonics, COBOL, `unsafe {`),
      each classified with its reason in `data/text_rules.json`. The Python AST family
      (`AST-001…012`), the taint family (`TAINT-001…004`), prompt-surface detection
      and blast-radius all read the same pass. `docs/ENGINE-MIGRATION.md` is the map.

- [ ] **Pinned engine, checked doctor, mechanical sync**
      `shengcun/rust_graph.json` pins the engine's source commit and binary hash;
      `scripts/sync_rust_graph.sh` builds, re-pins, runs the pin tests and pushes, and
      the rust-graph checkout calls it from a post-commit hook. `shengcun doctor`
      warns when the resolved binary is not the pinned build, so a stale build cannot
      masquerade as the one under test.

- [ ] **Equivalence as a shipped check, not a promise**
      `scripts/compare_facts_langs.py` and `scripts/compare_ast_family.py` print, per
      rule, what the old parser reported and the new one does not. `tests/` fails the
      build if a rule vanishes, is classified twice, or is reachable from both paths;
      the AST family is pinned to the old reader's `(rule, line)` set on a fixture.

## Static analysis

- [ ] **192 rules over 96 suffixes, one declarative rule shape**
      Each rule is data: id, matcher, severity, CWE, remediation and a benign sample
      the suite asserts must not fire. C, C++, C#, Ruby, PHP, Go, Rust, Swift, Kotlin,
      Scala, Solidity, COBOL, Zig, Fortran, Erlang, Elixir, Clojure, Haskell, Nim,
      Pascal, Fortran, VB and the rest produce the same finding record, so triage,
      SARIF export and reporting never care which grammar found the bug.

- [ ] **Interprocedural taint anchored at the sink**
      A finding lands on the call that reaches the network, the shell or the database,
      not on the entry symbol that mentions a name. Anything the engine cannot prove
      is graded a candidate, never a confirmed hit.

- [ ] **Custom rules in YAML, linted for ReDoS before they run**
      `rules` validates a rule file — structure, secret patterns, catastrophic
      backtracking — and a bad custom rule fails the same benign-sample test a
      built-in one does.

- [ ] **79 secret patterns with validators that reject look-alikes**
      Cloud keys, payment rails, CI tokens, SSH and PEM bodies, connection strings and
      JWTs, each backed by a structural check: a PEM header without a body is a
      constant, a database URL whose password repeats the user is a template default,
      the jwt.io sample is documentation, and `secrets --stdin` scans a blob that
      never reached a disk.

## Decide

- [ ] **Reachability, policy, attestations, lifecycle, blast radius**
      `reachability` asks whether a vulnerable dependency is actually called;
      `policy` + `suppressions` grade findings by a linted file with expiring
      suppressions; `attest` signs the finding set; `lifecycle` reports new, carried,
      fixed and regressed between runs; `blast-radius` follows a committed secret to
      the capability it grants — now from facts plus the line the secret sits on,
      with no second parser, and it prints its scope instead of overclaiming when the
      engine is missing.

## Dynamic testing

- [ ] **Two-identity authorisation matrix, bounded race testing, proof-based
      injection probes, JWT and reflected-XSS checks, captcha configuration**
      `authz_matrix` compares bodies as two sessions and anonymous; `race` fires a
      small controlled burst and diffs state; `inject/*` sends the minimum payload
      that produces a differential and reports only the probes whose response proves
      the behaviour; `jwt_rules` and `xss_reflect` confirm rather than suspect;
      `captcha` keeps provider configuration with the key's variable *name*, never
      the key.

- [ ] **External attack surface and certificate-transparency discovery**
      `easm` maps one authorised host as an outsider sees it; `crtsh` feeds it
      subdomains from certificate transparency logs. `discover` enumerates subdomains
      and takeover candidates for a domain you own, with no traffic to anyone else.

## Fix

- [ ] **AI remediation with a budget and an independent oracle**
      `ai-fix` drafts a patch through an OpenAI-compatible, Anthropic or Gemini
      provider, caps spend per day and per fix in a local ledger, then judges the
      result without trusting the model: the file must still parse, and the diff is
      classified FIXED, PARTIAL, WORSE or NO_CHANGE. Its scan uses the same fact pass
      as everything else, so it repairs what the scanner actually reports.

- [ ] **Prompt-injection guard around every file sent to a model**
      Code under repair is wrapped in nonce-delimited blocks and any instruction
      inside it is stripped. Prompt *surfaces* in the codebase are detected too —
      an interpolated value inside prompt text is `AGT-005`, graded by where the
      value came from.

## Gate and operate

- [ ] **Commit-condom pre-commit and pre-push checks, fail-closed**
      `gate` and `hook` reject a secret, an oversized diff, a foreign identity or a
      forbidden trailer locally, before the remote does; `hook install --global` wires
      it for every repository on the machine. `gate-fail-on-new` fails a pipeline on a
      newly introduced finding and leaves existing debt alone.

- [ ] **SARIF, SBOM, OSV, compliance mapping and an MCP server**
      `sarif` emits 2.1.0; `sbom` writes CycloneDX and queries OSV per component;
      `scan --compliance soc2|pci|hipaa|cis` annotates controls; `scan --attack`
      attaches MITRE ATT&CK Enterprise techniques; `mcp` serves read-only tools over
      stdio so an agent can drive the scanner without shell access.

- [ ] **Local dashboard, multi-client scanning, honest isolation tiers**
      `serve` renders the recorded findings on the machine, nothing leaving it;
      `scan-multi` treats each subdirectory as its own client; `isolation`, `jail`
      and `hwjail` report which confinement this host can actually provide instead of
      promising a sandbox it cannot run.

- [ ] **Streaming redaction across logs, pipes and reports**
      `redacting-filter` rewrites credentials before they reach a file, a log or a
      chat message, using the same pattern set as the scanner — one definition of
      "this is a credential" in the tool.
