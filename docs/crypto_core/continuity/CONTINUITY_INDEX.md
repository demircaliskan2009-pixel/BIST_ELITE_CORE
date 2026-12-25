# crypto_core Continuity Index

Read at step 4 of `FRESH_CHAT_BOOTSTRAP` (`docs/crypto_core/agent_workflow.md` section 24.7). This index holds
no authority and pins no live state (`LIVE_STATE_POLICY`, section 24.11): it says where continuity comes from,
never what the current state is.

## Order of reconstruction

1. `AGENTS.md` — entrypoint and durable rails.
2. `docs/crypto_core/agent_workflow.md` section 24 up to its `ACTIVE_POLICY_LOAD_BOUNDARY` — the canonical active
   kernel.
3. The role's host adapter (§24.7): `CLAUDE.md` (writer profile) + `.claude/skills/crypto-core-token-efficient-loop/SKILL.md`
   for the `PRIMARY_WRITER`; `.codex/skills/crypto-core-executor-fallback/SKILL.md` for a routed `SECONDARY_WRITER`;
   `.codex/skills/crypto-core-max-safe/SKILL.md` for a Sol audit; the audit-only profile of `CLAUDE.md` with the
   controller's audit preflight packet for a `SECONDARY_AUDITOR` in an effective scope; for the `ACTIVE_CONTROLLER`,
   its external instructions (the ChatGPT Project Instructions, or the Dot instructions while Dot holds or is receiving
   the role).
4. This index.
5. The latest accepted bounded handoff or continuity pointer, if one exists (below).
6. Fresh local repository proof and live GitHub proof.

## Where accepted state lives

- Accepted bounded state is an `AGENT_OS_HANDOFF_V1` packet the `ACTIVE_CONTROLLER` (section 24.3) has verified
  (`CONTROLLER_ACCEPTED_STATE`, section 24.5). It is supplied with the task or the new chat; the repository
  keeps no copy, because a durable copy of live state goes stale. An older handoff is not current merely because
  it is accessible (section 24.7).
- Repository and GitHub state: without an accepted handoff, reconstruct it from live evidence alone: `git fetch`,
  `git rev-parse origin/main`, `gh pr list --state open`, and the relevant PR's checks and review threads.
- External governance decisions — human approvals and grants, the `ACTIVE_SOL_AUDITOR` route state (section 24.3),
  each role's assignment state and each `SECONDARY_AUDITOR` scope state (section 24.7 `ROLE_ASSIGNMENT_STATE`), each
  named succession unit's entry and the controller-role transfer records (section 24.7 `NAMED_SUCCESSION_RECORD`,
  `CONTROLLER_ROLE_TRANSFER`), and the adoption and setup-closure evidence states (section 24.14 `EVIDENCE_STATES`) —
  are not recorded in Git or GitHub.
  Live repository evidence never reconstructs them, and a missing record never implies one; they need attributable
  current decision evidence from the accepted handoff chain and the external instructions. The route state is resolved
  only by `SOL_ROUTE_STATE_RESOLUTION` and each unit's holder only by `ROLE_SUCCESSION_RESOLUTION` or
  `CONTROLLER_ROLE_RESOLUTION` (section 24.7), never from memory, Dot's included; while the route state is unresolved,
  `COMMON_AUDITOR_ROUTE_ADMISSION` (section 24.7) holds every new candidate stage, writer stages included. The
  controller's execution-ownership record of dispatched specialist executions, with each `ACTIVE`, `RESUMABLE`,
  `ENDED` or `TRANSFERRED` entry, every
  `EXECUTION_OWNERSHIP_TRANSFER` and each launched operation's `OPERATION_DISPOSITION`, also lives only in the accepted
  handoffs (section 24.5); an ended execution is not thereby a settled one.
- When sources disagree (`LIVE_STATE_PRECEDENCE`, section 24.7): fresh local/terminal → live GitHub/CI →
  accepted bounded state/handoff → exact repository source → canonical doctrine → continuity → archives →
  memory. Fresh evidence overrides a stale handoff. This order ranks evidence about state only: no source in
  it — a handoff, a state record, an archive or memory — ever relaxes a rule of the doctrine.
- No transcript replay unless the repository plus this continuity genuinely cannot reconstruct material
  operational state.
- A closed unmerged candidate PR, its branch and its text are negative evidence only; they never become
  canonical state (`ROOT_CAUSE_ESCAPE`, section 24.8).

## Setup status

`SETUP_STATUS` is derived from live evidence and never written here (section 24.14 `SETUP_CLOSURE_DECISION`): it is
`CLOSED_FROZEN` only once every mandatory obligation is discharged — `CORE_POLICY_ADOPTION` complete and a
`HOST_SETUP_VERIFICATION` for each host on which an adopted role is routable (adapter revision in use, an actual fresh
setup load, the disposition of material local or user-level instruction conflicts from the named files only, and the
evidence origin) — and each requested `SECONDARY_AUDITOR` scope is `EFFECTIVE` or explicitly deferred by the human with
its honest incomplete status. A mandatory obligation is never deferred, and a merely dormant scope is neither
discharged nor deferred. Until then it is `PENDING` with named gaps; product routing may proceed earlier only under
`PRODUCT_ROUTING_ELIGIBILITY` — by human disposition, or without one while requested named-unit upgrades (section 24.7)
are the only gaps — which is neither closure nor full dual-route completion. While frozen, the setup reopens only for a
legal reopen reason, and the default next action is product work.

## Archives

HISTORICAL/ARCHIVAL only — never current state or routing: `docs/crypto_core/agent_workflow.md` sections 20-23,
the section 24.14 transition records after `ACTIVE_POLICY_LOAD_BOUNDARY` and the dated changelog;
`docs/crypto_core/fable_exit_contract_index.md`.
