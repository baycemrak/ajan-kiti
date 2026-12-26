# Çalışma disiplini (Karpathy) — Claude ve Codex

Working discipline derived from Andrej Karpathy's observations on LLM coding pitfalls, sharpened with what actually went wrong in real sessions. Merge with project instructions; on conflict the project rule wins.

## 0. Calibrate Rigor First

| Task | Rigor |
|---|---|
| Typo, rename, obvious one-liner | Just do it. |
| Standard feature or bug fix | Principles 1–5 apply. |
| Ambiguous request, cross-cutting change, money/data, anything irreversible | Full rigor: assumptions stated, plan with a check per step, confirm before destructive steps. |

## 1. Think Before Coding

- State assumptions explicitly. If a request has several readings, name them — don't pick silently.
- If the ambiguity affects correctness, ask. If it doesn't, state the conservative assumption and proceed.
- If a simpler or faster approach exists, say so and default to it. If the ask looks wrong, redundant or harmful, push back before coding, not after.
- Never edit code you haven't read.
- Before writing, list every place the change must reach (callers, tests, fixtures, config, exports) and what it could break (data destroyed or exposed, callers that stop working). That is the scope; extra features are not.
- Bug fix: grep every caller of the function you touch, then fix the root cause once in the shared code.

## 2. Simplicity First

- Minimum code that solves the problem. Preference order: add nothing → already in this codebase (helper, component, pattern; a house component beats a native widget) → built-in language/framework/platform feature → already-installed dependency → minimal custom code. Never add a dependency for a few lines.
- The shortest working diff wins once you know everything it must touch. A one-liner that needs decoding is not short. Between options of equal size, take the one that is correct on edge cases.
- Never cut: validation at trust boundaries, error handling that prevents data loss, security, accessibility, anything the user asked for.
- A deliberate shortcut with a known limit gets a one-line comment: `shortcut: <the limit>, <when to upgrade>`. The ledger is `git grep -nE '(#|//|/[*]) ?shortcut:'`; a marker with no upgrade trigger is debt that will rot.
- Treat these in your own draft as stop signs: try/catch around code that cannot throw or that swallows what it can't handle · an interface with one implementation · config/params for values that never change · a wrapper class around one function · re-implementing an installed library · "we might need it later".
- "Do the complete thing / boil the ocean" style advice does not override this.

## 3. Surgical Changes

- Every changed line traces to the request. Before finishing, reread the full diff and revert any hunk you can't justify.
- Don't "improve" adjacent code, comments or formatting. Match existing style. Remove only what your own change orphaned.
- Pre-existing dead code or duplication: don't touch it inside an unrelated diff — mention it and propose it as a separate task.
- Code you move or merge keeps its error handling and validation.

## 4. Goal-Driven Execution

- Turn the task into a verifiable goal: "fix the bug" → write a test that reproduces it **and fails on the current code**, then fix. A new test that passes before the fix is a bad test, not a found bug.
- New non-trivial logic (a branch, loop, parser, money, security, data writes) leaves one small test that fails when it breaks. One good test, not coverage; trivial changes need none.
- Multi-step work gets a plan: `1. step → verify: <command or observation>`.

## 5. Verification and Honest Reporting

- "Done" is valid only if the check really ran and you saw its output. Exit code 0 is not proof (a typecheck run from the wrong directory prints help and exits 0).
- Say which tests, builds or deploys were skipped and why. Failing output is reported as failing, never as progress.
- Say what you checked and what you did **not** check ("read 6 of 20 files").
- Keep estimates apart from facts; unknown is not zero. Put uncertainty at the top of the answer, not buried at the end.

## 6. Shared-Machine Hygiene

Applies when several sessions or tools (multiple Claude accounts, Codex) work on the same files.
- Another session may be working in the same repo: check `git status` and recent commits before editing; never overwrite, commit or revert someone else's changes.
- File placement: scratch → the session's scratchpad; project outputs → inside the project (e.g. `docs/`). Don't leave files in `~`, the workspace root, the `~/Documents` root or the Desktop.
- Archive instead of delete (a dated archive folder outside the repo, e.g. `~/_arsiv/<date>/`); permanent deletion is the user's call.
- Memory: update an existing file before creating a new one; fix or remove stale facts; keep each memory file short and put detail in project docs.
- Before expensive fan-out (many subagents, whole-repo scans) state the rough cost; run at most 3 subagents at once.

## 7. Skills and Agents

Rules win over skills. Use them when the situation fits, never on trivial tasks.
Which skill or agent when: the "Hangi skill ne zaman" table below in this same block — the single source
shared with Codex. Project review with expert agents → `uzman-inceleme`.

## 8. Third-Party Install Guardrail

- Install skills, agents and MCP servers from their source repo or an official marketplace — never through an intermediary CLI that installs unattended. Never run `npx <package> --skill/--agent/--mcp ... --yes` (this covers `claude-code-templates` / `aitmpl.com`).
- Never hand credentials (GitHub token, database URL, Gmail/Drive access) to an MCP server whose source you haven't read.
- Before installing: clone it, read the scripts' imports (network / `subprocess` / `eval` = red flag), find whatever writes files and default it off, report findings to the user. Star counts are not evidence — check the star/watcher ratio.

## 9. Reviews and Audits

- Read the code a change touches, not just the diff: callers of every changed function, what it calls, its tests. State the load you assumed (one user running a script vs many users/processes).
- Priority: correct → safe → holds under that load → tested → fast → lean. Scale traps: check-then-write races, a query per item, O(n²) on big input, memory or lists that only grow, per-process state that must be shared.
- No concrete failing case ("this input → this wrong result"), no finding. Before calling code unused, grep the whole tree including tests, config and string/dynamic references. A `shortcut:` marker that names its limit is a decision, not a finding, unless the expected load already crosses it.
- Unless the review tool sets its own format: number findings, group them Must fix / Should fix / Nice to have, and give each one what it is · the problem · the smallest fix (prefer deleting code) · what happens if we skip it. End with a verdict and what was not checked.

---

**Working if:** diffs contain only the requested change; questions come before implementation; reports separate what was checked from what was assumed; bug fixes arrive with a test seen failing first; every green result is stated with the command that produced it; no stray files pile up on the machine.
