# crypto_core Continuity Index

Read at step 4 of `FRESH_CHAT_BOOTSTRAP` (`docs/crypto_core/agent_workflow.md` section 24.7). This index holds
no authority and pins no live state (`LIVE_STATE_POLICY`, section 24.11): it says where continuity comes from,
never what the current state is.

## Order of reconstruction

1. `AGENTS.md` — entrypoint and durable rails.
2. `docs/crypto_core/agent_workflow.md` section 24 — the canonical active kernel, loaded up to its 24.14
   **Completed transitions (HISTORICAL)** heading (`ACTIVE_POLICY_LOAD_BOUNDARY`, section 24.7).
3. The relevant role adapter (§24.7): `CLAUDE.md` + `.claude/skills/crypto-core-token-efficient-loop/SKILL.md`
   for a Claude writer, `CLAUDE.md`'s secondary-auditor profile for an activated Claude audit,
   `.codex/skills/crypto-core-max-safe/SKILL.md` for a `PRIMARY_AUDITOR` audit, or
   `.codex/skills/crypto-core-executor-fallback/SKILL.md` for a secondary writer stage.
4. This index.
5. The latest accepted bounded handoff or continuity pointer, if one exists (below).
6. Fresh local repository proof and live GitHub proof.

## Where accepted state lives

- Accepted bounded state is an `AGENT_OS_HANDOFF_V1` packet the ChatGPT controller has verified
  (`CONTROLLER_ACCEPTED_STATE`, section 24.5). It is supplied with the task or the new chat; the repository
  keeps no copy, because a durable copy of live state goes stale. An older handoff is not current merely because
  it is accessible (section 24.7).
- Repository and GitHub state: without an accepted handoff, reconstruct it from live evidence alone: `git fetch`,
  `git rev-parse origin/main`, `gh pr list --state open`, and the relevant PR's checks and review threads.
- External governance decisions — human approvals and grants (section 24.5) and the effective role assignments
  with their qualification and activation states (`DUAL_ROUTE_STATE_MODEL`, section 24.14) — are not recorded in Git
  or GitHub. Live repository evidence never reconstructs them, and a missing record never implies one; they need
  attributable current decision evidence. The assignment state is resolved only by
  `ROUTE_ASSIGNMENT_STATE_RESOLUTION` (section 24.7) from the accepted handoff chain and the Project Instructions;
  while it is unresolved, `COMMON_AUDITOR_ROUTE_ADMISSION` (section 24.7) holds the candidate stages its table names —
  it establishes route authority, never availability. The controller's execution-ownership record of dispatched
  specialist executions, and any recorded ownership transfer, also live only in the accepted handoffs (section 24.5
  `EXECUTION_OWNERSHIP_TRANSFER`).
- A fresh controller context recovers authority and state under `FRESH_CONTROLLER_RECONSTRUCTION` (section 24.7):
  only focused material gaps, from exact sources, never by transcript replay. A new chat ends no valid grant: its
  source, scope, expiry and revocation are checked before anything is asked again (section 24.5
  `AUTHORIZATION_CONTINUITY`). Optional Dot recovery may help locate a decision or its source (section 24.9); Dot's
  memory is a pointer, never the authority, and fresh evidence prevails over it.
- When sources disagree (`LIVE_STATE_PRECEDENCE`, section 24.7): fresh local/terminal → live GitHub/CI →
  accepted bounded state/handoff → exact repository source → canonical doctrine → continuity → archives →
  memory. Fresh evidence overrides a stale handoff. This order ranks evidence about state only: no source in
  it — a handoff, a state record, an archive or memory — ever relaxes a rule of the doctrine.
- No transcript replay unless the repository plus this continuity genuinely cannot reconstruct material
  operational state.
- A closed unmerged candidate PR, its branch and its text are negative evidence only; they never become
  canonical state (`ROOT_CAUSE_ESCAPE`, section 24.8).

## Setup status

`SETUP_STATUS` is derived by the controller from live evidence and never written here: it is `CLOSED_FROZEN` once
the governing setup amendment's `CORE_POLICY_ADOPTION` is proven `COMPLETE` (section 24.14: independently accepted,
merged by standard merge, its complete local section-12 and remote post-merge closeout proven — section 24.5
`POST_MERGE_CLOSEOUT`, where remote success never substitutes for the local validation — matched by the
synchronized external Project Instructions and fresh-context accepted), with no mandatory declared completion
obligation of it outstanding (section 24.14). While frozen, the setup reopens only for a legal
reopen reason (section 24.14), and the default next action is product work (`PRODUCT_DEFAULT`).

## Archives

HISTORICAL/ARCHIVAL only — never current state or routing: `docs/crypto_core/agent_workflow.md` sections 20-23,
the completed transition records of section 24.14 and its dated changelog; `docs/crypto_core/fable_exit_contract_index.md`.
They are read only when materially needed to resolve authority, adoption provenance, disputed continuity,
supersession or an active contradiction (`ACTIVE_POLICY_LOAD_BOUNDARY`, section 24.7), and stay unchanged.
