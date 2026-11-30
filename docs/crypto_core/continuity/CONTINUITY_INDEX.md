# crypto_core Continuity Index

Read at step 4 of `FRESH_CHAT_BOOTSTRAP` (`docs/crypto_core/agent_workflow.md` section 24.7). This index holds
no authority and pins no live state (`LIVE_STATE_POLICY`, section 24.11): it says where continuity comes from,
never what the current state is.

## Order of reconstruction

1. `AGENTS.md` — entrypoint and durable rails.
2. `docs/crypto_core/agent_workflow.md` section 24 — the canonical active kernel.
3. The relevant host adapter: `CLAUDE.md` + `.claude/skills/crypto-core-token-efficient-loop/SKILL.md` for
   Claude, `.codex/skills/crypto-core-executor-fallback/SKILL.md` for a routed Codex writer, or
   `.codex/skills/crypto-core-max-safe/SKILL.md` for an independent Codex audit (§24.7).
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
- External governance decisions — human approvals, the `ACTIVE_SOL_AUDITOR` route state (section 24.3) and section
  24.15 conditional-role admission records — are not recorded in Git or GitHub. Live repository evidence never reconstructs them, and a missing record never implies
  one; they need attributable current decision evidence. The route state is resolved only by
  `SOL_ROUTE_STATE_RESOLUTION` (section 24.7) from the accepted handoff chain and the Project Instructions; while it
  is unresolved, `COMMON_AUDITOR_ROUTE_ADMISSION` (section 24.7) holds every new candidate stage, writer stages
  included. The controller's execution-ownership record of dispatched specialist executions, with each execution's
  section 24.15 disposition and the lifecycle's recovery budget, also lives only in the accepted handoffs (section
  24.5).
- When sources disagree (`LIVE_STATE_PRECEDENCE`, section 24.7): fresh local/terminal → live GitHub/CI →
  accepted bounded state/handoff → exact repository source → canonical doctrine → continuity → archives →
  memory. Fresh evidence overrides a stale handoff. This order ranks evidence about state only: no source in
  it — a handoff, a state record, an archive or memory — ever relaxes a rule of the doctrine.
- No transcript replay unless the repository plus this continuity genuinely cannot reconstruct material
  operational state.
- A closed unmerged candidate PR, its branch and its text are negative evidence only; they never become
  canonical state (`ROOT_CAUSE_ESCAPE`, section 24.8). After adoption of section 24.15, an `OPERATIONAL_RELAUNCH` may
  reuse the content of a candidate closed after that adoption for an operational reason only as input that its own
  fully re-audited lifecycle re-proves; that content lends no authority and keeps its authorship: the closed
  lifecycle's execution-ownership record in the accepted handoffs supplies its implementing and repairing model ids,
  which join the relaunch's implementer set (section 24.4 `NO_SELF_AUDIT`), and unattributable content is not reused.

## Setup status

`SETUP_STATUS` is derived from live evidence and never written here: it is `CLOSED_FROZEN` once the
minimal-kernel setup PR is proven independently accepted, merged, post-merge verified and fresh-chat accepted
(section 24.14). While frozen, the setup reopens only for a legal reopen reason, and the default next action is
product work.

## Archives

HISTORICAL/ARCHIVAL only — never current state or routing: `docs/crypto_core/agent_workflow.md` sections 20-23
and its dated changelog; `docs/crypto_core/fable_exit_contract_index.md`.
