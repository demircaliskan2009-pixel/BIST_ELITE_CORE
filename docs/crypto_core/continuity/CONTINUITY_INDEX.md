# crypto_core Continuity Index

Read at step 4 of `FRESH_CHAT_BOOTSTRAP` (`docs/crypto_core/agent_workflow.md` section 24.7). This index holds
no authority and pins no live state (`LIVE_STATE_POLICY`, section 24.11): it says where continuity evidence comes from,
never what the current state is or what to decide.

## Order of reconstruction

1. `AGENTS.md` — entrypoint and project rails.
2. `docs/crypto_core/agent_workflow.md` section 24 — the single owner of every operational decision (section 24.1).
3. The host adapter for the session's role and host (section 24.7): `CLAUDE.md` +
   `.claude/skills/crypto-core-token-efficient-loop/SKILL.md` for a Claude writer,
   `.codex/skills/crypto-core-executor-fallback/SKILL.md` for a Codex writer, or
   `.codex/skills/crypto-core-max-safe/SKILL.md` for an auditor or auditor qualification.
4. This index.
5. The latest accepted bounded handoff or continuity pointer, if one exists (below).
6. Fresh local repository proof and live GitHub proof.

## Where evidence lives

- Accepted bounded state is an `AGENT_OS_HANDOFF_V1` packet the ChatGPT controller has verified
  (`CONTROLLER_ACCEPTED_STATE`, section 24.5). It is supplied with the task or the new chat; the repository
  keeps no copy, because a durable copy of live state goes stale. An older handoff is not current merely because
  it is accessible (section 24.7).
- Repository and GitHub state: without an accepted handoff, reconstruct it from live evidence alone: `git fetch`,
  `git rev-parse origin/main`, `gh pr list --state open`, and the relevant PR's checks and review threads.
- External governance decisions — human approvals, route admission records and the `SOL_ROUTE_STATE` record
  (section 24.7 `ROUTE_RECORDS`) — are not recorded in Git or GitHub. Live repository evidence never reconstructs
  them, and a missing record never implies one; they come from the accepted handoff chain and the records the Project
  Instructions identify.
- The execution-ownership record (section 24.5) — each dispatched execution with its stage, route, disposition,
  checkpoint and resumability, plus each lifecycle's semantic and recovery counts, authorship set and inherited
  blocker identities — also lives only in the accepted handoffs.
- When sources disagree, `LIVE_STATE_PRECEDENCE` (section 24.7) ranks the evidence; it ranks evidence about state
  only and never relaxes a rule.
- No transcript replay unless the repository plus this continuity genuinely cannot reconstruct material
  operational state.
- A closed unmerged candidate PR, its branch and its text are negative evidence only; they never become canonical
  state or lend authority (section 24.8 `RELAUNCH`), while their authorship and blocker identities carry forward.

## Setup status

`SETUP_STATUS` is derived from live evidence and never written here (section 24.14 `SETUP_FREEZE`).

## Archives

HISTORICAL/ARCHIVAL only — never current state or routing: `docs/crypto_core/agent_workflow.md` sections 20-23
and its dated changelog; `docs/crypto_core/fable_exit_contract_index.md`.
