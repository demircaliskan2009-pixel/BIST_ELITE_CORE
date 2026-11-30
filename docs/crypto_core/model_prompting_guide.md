# crypto_core Model Prompting Guide

How to WRITE serious prompts for the crypto_core Agent OS. Authority: `docs/crypto_core/agent_workflow.md` section 24,
which owns every routing, admission, audit, lifecycle, recovery and runtime decision (section 24.1); this guide decides
none of them and only shows where each decision's inputs go in a prompt. Claude templates:
`docs/crypto_core/agent_prompts/opus5_prompting_playbook.md`. Host execution details: the adapters named in section
24.7. Research protocol: `docs/crypto_core/deep_research_protocol.md`. Nothing here proves repository state or
authorizes an action.

## 1. Serious prompt shape

Use the section 24.6 `SERIOUS_PROMPT_COMPILER` fields in their canonical order and cite owning clauses instead of
pasting doctrine (`PROMPT_COMPACTION_V1`). What belongs in each field:

- `TASK_INTENT` — one intent, first; never an implementation together with its own audit.
- `SEMANTIC_BOUNDARY` — the one contract, its supported paths and its completion condition, sized as the largest safe
  semantic closure (section 24.8); never a file-count or LOC target.
- `STATE_PIN` — repository, base, head and tree, PR and open-PR state, the source and time of the snapshot, and any
  `APPROVAL_SOURCE_PACKET` (section 24.5). The rest follows the intake path (section 24.6 `INTAKE_PATHS`): for an
  audit, the check and thread snapshots (section 24.4); for a qualification, the authorization and the frozen
  examples instead of a PR; for a recovery, the disposition and the named checkpoint or audit head.
- `MODEL_RUNTIME_PROOF` — the dispatch decision of section 24.3: route and its status (primary or conditional), the
  `COMMON_AUDITOR_ROUTE_ADMISSION` result (section 24.7), the exact `MODEL_ID_REQUIRED`, host, the literal effort the
  controller fixed (section 24.12), the admission path, thinking required, and for a conditional route the step-3
  selection evidence and the whole-stage judgement. For an audit, the candidate's authorship set (section 24.4); for
  `PATH_B`, the human selection attestation and the admission decision. A qualification carries its
  `QUALIFICATION_DISPATCH` record instead of a route admission or authorship set; a recovery adds its
  `EXECUTION_ACCOUNTING` with the reserved unit. Ask for the runtime block as the first output.
- `ALLOWED_FILES` — exact paths, or `READ_ONLY`.
- `INVARIANTS` — task-specific invariants; standing rails by reference.
- `BLOCKER_INVENTORY` — inherited identities by semantic defect with evidence; for a repair the complete audited set;
  for a re-audit or audit recovery the earlier identities.
- `VALIDATION_MATRIX` — the exact local ladder and who owns each remote gate (section 24.5).
- `GITHUB_AUTHORIZATION` — granted and not-granted actions listed separately; merge never implied.
- `FORBIDDEN`, `STOP_CONDITIONS` — standing rails plus stage-specific limits; shortening never drops one.
- `HANDOFF` — `AGENT_OS_HANDOFF_V1` (or `COMPACT_AUDIT_HANDOFF`) with the `EXECUTION_ACCOUNTING` line and exactly one
  next safe action.

Keep each field to task-specific material: failure tails only, no history replay, no redundant prose, no claim of a
cache hit or measured saving. Respect platform safeguards: never request hidden reasoning, credentials or unrelated
session data (section 24.6 `CONTROLLER_PROMPT_SAFETY_AND_SCOPE_V1`).

## 2. Shared template

```text
TASK_INTENT: <one stage: IMPLEMENTATION | REPAIR | RECOVERY | AUDIT | REAUDIT | QUALIFICATION | ARCHITECTURE | CLOSEOUT>
SEMANTIC_BOUNDARY: <contract, supported paths and completion condition>
STATE_PIN: <repository, base, head/tree, PR state, snapshot source and time, approval source if any>
MODEL_RUNTIME_PROOF: <§24.3 dispatch record; §24.7 route admission; required id, host, literal effort, path, thinking>
ALLOWED_FILES: <exact scope or READ_ONLY>
INVARIANTS: <task-specific invariants; standing rails by reference>
BLOCKER_INVENTORY: <inherited identities and exact evidence, or NONE>
VALIDATION_MATRIX: <required local checks, remote gates and owners>
GITHUB_AUTHORIZATION: <exact granted actions and limits; merge NOT AUTHORIZED unless separately granted>
FORBIDDEN: <standing rails and stage-specific exclusions>
STOP_CONDITIONS: <evidence failures, scope and authority boundaries>
HANDOFF: <§24.6 packet, EXECUTION_ACCOUNTING line, one next safe action>
```

Stage notes — where the inputs go, not what the rules are:

- **Implementation (primary writer):** name the contract, entry points, invariants and negative cases; give the
  validation ladder and the publication grant. Use the Opus playbook templates.
- **Conditional writer:** the same contract and validation, plus the dispatch evidence in `MODEL_RUNTIME_PROOF`. For a
  CLI writer name the literal configuration option and ask for proof the execution accepted it; for desktop name the
  selector label. Ask for both the controller record and the writer's own pre-mutation proof in `HANDOFF`.
  [Codex configuration reference](https://learn.chatgpt.com/docs/config-file/config-reference)
- **Recovery writer (section 24.8 `WRITER_RECOVERY`, intake path C):** put the D3 or D4 disposition and the named
  checkpoint with each component's proof (published point, local commits, the content identity of uncommitted edits)
  in `STATE_PIN`, the new action grant and the remaining publication steps in `GITHUB_AUTHORIZATION`, and every earlier
  writer of the lifecycle in the authorship set; require full validation of the final tree and no duplicate
  publication — a completed publication yields only the handoff. A retained continuation (D2) gets no new prompt.
- **Audit or re-audit:** the section 24.4 preflight packet inside the canonical fields; ask for the complete material
  P1/P2 set in one READ_ONLY pass, and for a re-audit the delta first, then the whole contract. For a `REPAIR_ONLY`
  first audit add the eligibility record and failure classification and ask for `CI_GATE_BLOCKERS` separately.
- **Audit recovery (section 24.8 `AUDIT_RECOVERY`):** the same head and preflight as the interrupted audit, with every
  finding identity it disclosed in `BLOCKER_INVENTORY`.
- **Consolidated repair:** the entire blocker set, including confirmed `CI_GATE_BLOCKERS`, with the expected
  regression proof per defect.
- **Qualification (section 24.3 `QUALIFICATION_DISPATCH`, intake path A):** frozen read-only examples with
  independently established material defects, negative controls and clean paths (at least one whole-contract
  review), a withheld reference inventory, the controller-fixed native literal, `STANDARD` speed and the runtime path;
  one fresh-context verdict per example with evidence for every blocker; no live candidate, PR, candidate CI or
  authorship set. A writer qualification uses a frozen task in an isolated checkout with no publication.
- **Root-cause escape or operational relaunch (section 24.8 `RELAUNCH`):** the controller's decision names the ended
  lifecycle's recorded terminal cause and semantic-obligation status that make the form eligible, the changed
  boundary where required, the accepted starting point, the inherited blocker identities and the inherited
  authorship set.

## 3. Prompting by model

- **Claude Opus 5.5:** give the complete boundary up front and let it finish the loop; see the Opus playbook.
- **GPT-6.2 Astra (conditional writer):** name the dependency chain, the financial or authority boundary and the
  negative case that would expose a broken link; for difficult repairs require root-cause and regression evidence.
- **Sol auditors and other auditor routes:** state the declared contract and its supported paths precisely so
  materiality can be judged; never inflate the prompt to consume allowance, and keep status and CI polling out of it.
- **Deep Research:** a CONTROLLER_TO_DEEP_RESEARCH packet with the exact question, why current external facts are
  required, the pinned repository state and files, primary-source requirements, prohibited weak sources, evidence
  buckets, forbidden mutations and the expected output. Reuse research only while the question, the relevant
  repository state and the source versions are materially unchanged.

## 4. Anti-patterns

Trusting a report because it is detailed; feeding a repair one finding at a time; pasting whole doctrine into a prompt;
asking a model to infer live repository state; hiding merge authority inside a general permission; requesting `max`
without the named trigger of section 24.12; restating a section 24 rule in a prompt in different words instead of
citing it.
