# Capabilities

What Shengcun does today, generated from the private repository: 45 languages,
287 static rule ids, 95 secret patterns, 26 CLI subcommands, plus the dynamic
module set on the research branches (`authz_matrix`, `race`, `inject/*`, `jwt_rules`,
`xss_reflect`, `captcha`, `pentest/*`). Every item below names code that exists.

## Static analysis

- [ ] **287 rules over 45 languages, one declarative rule shape**
      Each language module is a table of rules: id, matcher, severity, CWE,
      remediation and a benign sample the suite asserts must not fire. C, C++,
      C#, Ruby, PHP, Go, Rust, Swift, Kotlin, Scala, Solidity, COBOL, Zig and
      thirty more all produce the same finding record, so triage, SARIF export
      and reporting never care which grammar found the bug.

- [ ] **AST and interprocedural taint, anchored at the sink**
      Python and JavaScript get a real AST pass; cross-function taint follows
      values through call graphs so a finding lands on the call that reaches the
      network or the shell, not on the entry symbol that merely mentions a name.
      Anything a rule cannot prove is graded a candidate, never a confirmed hit.

- [ ] **Custom rules in YAML, loaded beside the built-in tables**
      `feat/custom-rules-yaml` adds a rule file users own: match, message,
      severity, CWE and remediation, merged into the same engine as the shipped
      rules and covered by the same regression suite. A team can encode the one
      pattern its own codebase keeps repeating without forking the scanner, and
      a bad custom rule fails the same benign-sample test a built-in one does.

- [ ] **95 secret patterns with validators that reject look-alikes**
      Cloud keys, payment rails, CI tokens, SSH and PEM bodies, connection
      strings and JWTs, each backed by a structural check: a PEM header without
      a body is a constant, a database URL whose password repeats the user is a
      template default, the jwt.io sample token is documentation, a generated
      file's payload is still scanned even though its code shape is skipped.

## Decide

- [ ] **Reachability: is the vulnerable dependency actually called?**
      A CVSS 9.8 in an unused transitive package should not outrank a called
      one. `reachability` resolves the import path from the project's own code
      into the dependency and reports whether a vulnerable function is reached,
      which is what `pr-bot` uses to comment only on what a pull request's diff
      can actually execute.

- [ ] **Policy as code, with suppressions that expire**
      Accept, reject and downgrade are rules in a file that is linted, tested and
      explained by `policy`, not comments in code. A suppression carries an
      owner, a reason and an expiry, `suppressions` audits the ones whose reason
      has passed, and the same policy grades a diff in CI and a scan on a laptop.

- [ ] **Signed attestations with imported evidence**
      `attest` signs the finding set a scan produced, so a build can prove which
      tree yielded which results and nobody can swap the report afterwards.
      Evidence is imported from what actually happened — a HAR capture, a
      recorded request — so a finding travels with the response that proved it
      rather than with a paragraph claiming one.

- [ ] **Lifecycle tracking: new, carried, fixed, regressed**
      `lifecycle` diffs each run against the last: what appeared, what survived,
      what was fixed, what came back, and how long each took to close. That
      history is the difference between "we scanned last night" and "we closed
      41 and reopened three", and it is the number a customer asks for.

- [ ] **Blast radius: what a committed secret can actually reach**
      `blast-radius` follows a credential from the commit to the capability it
      grants — the API it authenticates, the data it reads, the action it takes —
      so rotation is prioritised by reach instead of by the pattern's name.

## Dynamic testing

- [ ] **Two-identity authorisation matrix for IDOR and broken access control**
      `authz_matrix` requests the same URLs as two sessions and anonymous, then
      compares bodies rather than status codes, because a redirect to a login
      page is not a 200. It exists because the highest-value bug class in a live
      application is an object one account can read and the other should not.

- [ ] **Race testing on state-changing endpoints with bounded concurrency**
      `race` fires a small, controlled burst at one endpoint and compares the
      resulting state, so double-spend, double-claim and coupon-reuse defects
      surface as evidence rather than as a theory. Concurrency, count and delay
      are parameters; the tool refuses to turn into a load test.

- [ ] **Proof-based injection probes: SQLi, SSRF, SSTI, request smuggling**
      `scanners/inject/*` sends the minimum payload that produces a differential
      — a boolean pair, a DNS callback, a template evaluation, a smuggled prefix
      — and reports only the probes whose response proves the behaviour. No
      blind fuzzing and no "possible injection" claims.

- [ ] **JWT and reflected-XSS rules for the two bugs static rules always miss**
      `jwt_rules` checks algorithm confusion, `none`, weak keys and missing
      verification on tokens it can see; `xss_reflect` confirms reflection by
      finding the payload in an executable context, not by finding the string.
      Both are the dynamic counterpart of the static rule tables.

- [ ] **Captcha provider configuration for probes that hit a challenge wall**
      `captcha` keeps provider, endpoint, key reference and timeout in one place
      — 2captcha, capsolver or a custom vendor — and every dynamic check that
      needs a token asks it. A committed config carries only the *name* of the
      key's environment variable, never the key, so a CI job can inject a secret
      without writing one to disk.

- [ ] **External attack surface and certificate-transparency discovery**
      `easm` maps one authorised host as an outsider sees it: transport and
      cookie posture, metadata paths, CORS reflection, stack-disclosing errors.
      The `crtsh` work feeds it subdomains from certificate transparency logs,
      so the surface map covers names DNS brute force would never guess.

- [ ] **Adapter layer for the tools a real engagement already uses**
      `pentest/*` wraps Frida, Impacket, Metasploit and MobSF behind one
      interface, so an authorised engagement moves from discovery to the tool
      the operator already trusts without leaving the report pipeline.

## Fix

- [ ] **AI remediation with a budget and an independent oracle**
      `ai-fix` drafts a patch through an OpenAI-compatible, Anthropic or Gemini
      provider, caps spend per day and per fix in a local ledger, then judges the
      result without trusting the model: the file must still parse, and the
      diff is classified FIXED, PARTIAL, WORSE or NO_CHANGE.

- [ ] **Prompt-injection guard around every file sent to a model**
      The code under repair is wrapped in nonce-delimited blocks and any
      instruction found inside it is stripped, so a repository cannot talk the
      model into "fixing" a file into something else. The guard is a tested
      module, not a sentence in a prompt.

- [ ] **Mechanical fixes with no model in the loop**
      `fix` handles the changes that need no judgement — TLS verification on,
      dependency pinned, deprecated call replaced with its bounded equivalent —
      deterministically, so the diff is small and reviewable by the same gate as
      everything else.

## Gate and operate

- [ ] **Commit-condom pre-commit and pre-push checks, fail-closed**
      `gate` and `hook` reject a secret, an oversized diff, a foreign identity or
      a forbidden trailer locally, before the remote does, and `gate-fail-on-new`
      makes a pipeline fail on a newly introduced finding while leaving existing
      debt alone. Every rule exists because a remote refused a push once.

- [ ] **SARIF, SBOM and the OSV advisory path for CI**
      `sarif` emits 2.1.0 for code scanning, `sbom` writes CycloneDX and queries
      OSV per component, so a dependency finding arrives with its advisory,
      fixed version and the path that pulled it in.

- [ ] **Local dashboard and multi-client scanning**
      `serve` renders the recorded findings — open, changed, recent rule
      activity — on the machine, nothing leaving it; `scan-multi` treats each
      subdirectory as its own client and writes that client's report, so an
      agency runs one command instead of a loop of drifting scripts.

- [ ] **Isolation tiers and hardware jail, reported honestly**
      `isolation`, `jail`, `hwjail` report which confinement this host can
      actually provide — kernel jail, KVM hardware jail, container capabilities
      and host paths — instead of promising a sandbox the machine cannot run.

- [ ] **Streaming redaction across logs, pipes and reports**
      `redacting-filter` rewrites credentials before they reach a file, a log or
      a chat message, using the same 95 provider patterns as the scanner, so
      there is exactly one definition of "this is a credential" in the tool.
