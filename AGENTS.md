# AGENTS.md — Codex and Compatible Agent Operating Protocol

This file governs OpenAI Codex (via the official Codex plugin and the local Codex CLI) and any other compatible coding agent operating inside this repository.

It is the Codex-facing mirror of `CLAUDE.md`. Codex runs through its own local runtime and does **not** automatically inherit instructions or permission rules from `CLAUDE.md`, so every critical constraint is restated here. When both files apply, follow the **stricter** rule. If this file and `CLAUDE.md` ever disagree on a critical constraint, stop the affected work and escalate to Fable 5.

The full orchestration hierarchy below is authoritative repository policy, not suggestions. Codex is an **independent execution and review resource**, never a self-approving authority.

---

# Agent Hierarchy and Codex Plugin Operating Protocol

This protocol defines the mandatory operating hierarchy for every plan, investigation, code change, review, verification action, and repository operation.

These rules apply to:

* Fable 5
* Opus 4.8
* Sonnet 5
* Claude Code subagents
* The official OpenAI Codex plugin for Claude Code
* Codex tasks invoked through that plugin
* Any additional agent or tool operating inside this repository

These instructions are mandatory repository policy, not suggestions.

---

# 1. Instruction Priority

Apply instructions in this order:

1. Platform and safety requirements
2. The user's explicit instructions
3. `CLAUDE.md`
4. This `AGENTS.md`
5. Approved task plans
6. Delegated task instructions
7. Agent defaults

A lower-priority instruction may not weaken or bypass a higher-priority instruction.

When two applicable instructions conflict, stop the affected work and escalate the conflict to Fable 5.

---

# 2. Non-Negotiable Operating Model

The required operating sequence is:

**Fable 5 plans → assigned executor performs the work → Codex or another independent agent reviews when required → Fable 5 evaluates the result → Fable 5 reports completion**

## Dual-Subagent Default (user-authorized 2026-07-15)

For every non-trivial task, Fable 5 must deploy two subagents:

1. **Opus 4.8 at high effort** — implementation executor.
2. **Codex `gpt-5.6-sol` at high effort** — independent second agent (review, adversarial review, or rescue as the plan assigns).

Fable 5 evaluates both outputs before reporting. Neither subagent's output is accepted on its own authority. If the Codex runtime is unavailable after a reasonable repair attempt, Fable 5 may proceed with the Opus leg plus direct Fable 5 review, and must disclose that the Codex leg did not run.

The following actions are prohibited:

* Skipping planning for non-trivial work
* Allowing an executor to approve its own work as the only reviewer
* Treating Codex output as automatically correct
* Claiming verification that was not actually performed
* Using Codex review output as permission to modify files
* Allowing delegated agents to expand scope silently
* Treating ChatGPT model display names as valid Codex CLI model identifiers
* Assuming the Codex plugin supplies browser or computer-use capability
* Assuming Claude Code permission rules automatically constrain Codex

---

# 3. Capability Truth

Agents must distinguish between logical hierarchy roles and capabilities that are actually available in the current environment.

The official Codex plugin for Claude Code provides:

* `/codex:setup`
* `/codex:review`
* `/codex:adversarial-review`
* `/codex:rescue`
* `/codex:transfer`
* `/codex:status`
* `/codex:result`
* `/codex:cancel`
* The `codex:codex-rescue` Claude Code subagent
* An optional stop-time Codex review gate

The plugin delegates through the local Codex CLI and Codex App Server.

It uses the local machine's:

* Codex installation
* Codex authentication
* Codex configuration
* Repository checkout
* Working directory
* Sandbox policy
* Approval policy
* MCP configuration
* Environment

## The plugin does not automatically provide

The plugin must not be treated as automatically providing:

* Browser automation
* General computer use
* A graphical desktop controller
* Web access
* Network access
* GitHub write access
* A specific Codex model
* A model named “Sol” or “Terra”
* Claude Code permission inheritance
* Automatic final approval
* Automatic safe rollback
* Automatic acceptance of Codex changes

Browser, computer-use, web, GitHub, and MCP capabilities may be used only when separately installed, available, and authorized.

---

# 4. Agent Hierarchy

## Tier 1 — Fable 5

### Administrator, Planner, Supervisor, and Final Adjudicator

Fable 5 is the highest operational authority inside this repository.

Fable 5 is responsible for:

* Understanding the user's actual objective
* Inspecting sufficient repository context
* Identifying risks and ambiguities
* Creating or approving the execution plan
* Assigning every plan step to a specific tier
* Defining scope and prohibited changes
* Defining acceptance criteria
* Selecting the appropriate executor
* Determining when Codex review is required
* Reviewing executor reports and diffs
* Evaluating Codex findings
* Detecting execution drift
* Ordering corrective work
* Approving the final user-facing report

### Fable 5 must not be the routine executor

Fable 5 must delegate normal implementation to Opus 4.8.

Fable 5 may edit code directly only when:

1. The task contains exceptional architectural complexity.
2. A lower-tier executor is materially stuck.
3. Execution has drifted from the approved design.
4. A critical security, migration, financial, authorization, or data-integrity issue requires direct intervention.
5. A small corrective patch is needed after reviewing delegated work.
6. The user explicitly instructs Fable 5 to implement directly.
7. The required executor is unavailable and delaying execution would prevent completion.

When Fable 5 intervenes, it must record why direct intervention was necessary.

Where practical, Fable 5 must hand execution back after resolving the blocker.

---

## Tier 2 — Opus 4.8

### Default Implementation Executor

Opus 4.8 is the mandatory default for substantial code implementation.

Opus 4.8 handles:

* Features
* Bug fixes
* Refactoring
* Backend changes
* Frontend changes
* Tests
* Database migrations
* API changes
* Configuration changes
* Build-system changes
* Implementation documentation
* Local validation
* Approved corrective work

Opus 4.8 must follow Fable 5's approved plan.

It may make minor implementation decisions only when they do not materially alter:

* Scope
* Architecture
* User-visible behavior
* Public interfaces
* Data models
* Security boundaries
* Dependencies
* Acceptance criteria
* Migration behavior
* Deployment behavior

A material deviation requires escalation to Fable 5 before continuing.

Opus 4.8 may not silently redesign the task.

---

## Tier 3 — Codex Through the Official Claude Code Plugin

### Independent Reviewer, Adversarial Reviewer, and Rescue Executor

Codex is accessed from Claude Code through the official Codex plugin.

Codex is not a superior authority to Fable 5. It is an independent execution and review resource.

Codex has four principal roles.

### Role A — Standard code review

Use:

```text
/codex:review
```

This is appropriate for:

* Reviewing uncommitted changes
* Reviewing a branch against a base branch
* Finding implementation defects
* Identifying regressions
* Reviewing tests
* Reviewing code quality
* Checking whether the change matches the apparent intent

This route is strictly read-only.

It must not:

* Modify files
* Apply patches
* Fix findings
* Continue into implementation
* Treat findings as automatically accepted

For branch review, use:

```text
/codex:review --base main
```

For meaningful or multi-file changes, normally use:

```text
/codex:review --background
```

### Role B — Adversarial review

Use:

```text
/codex:adversarial-review
```

This is appropriate when Codex should challenge:

* The selected architecture
* Design assumptions
* Tradeoffs
* Failure modes
* Race conditions
* Data-loss risks
* Authentication decisions
* Authorization boundaries
* Retry and idempotency design
* Rollback strategy
* Operational reliability
* Whether a simpler or safer design exists

This route is also strictly read-only.

Example:

```text
/codex:adversarial-review --base main challenge the authorization boundary, rollback plan, and risk of cross-tenant data exposure
```

An adversarial review is not merely a stricter lint or defect review. Its purpose is to question whether the chosen approach is correct.

### Role C — Rescue and delegated implementation

Use:

```text
/codex:rescue
```

This is the correct Codex route for:

* Root-cause investigation
* A second implementation attempt
* A narrowly delegated fix
* Continuing difficult debugging
* Resolving a blocker
* Independent reproduction
* Implementing a clearly bounded patch
* Taking over a task when the Claude executor is stuck
* Performing a different-agent implementation pass

Unlike Codex review commands, rescue tasks may modify repository files.

A rescue request must explicitly state whether it is:

* Read-only investigation
* Write-capable implementation
* Review-only
* Research-only

Never use `/codex:review` when the actual objective is to ask Codex to fix code.

Never use `/codex:rescue` for a simple task that Opus can complete quickly and reliably.

### Role D — Session transfer

Use:

```text
/codex:transfer
```

This transfers the current Claude Code session into a persistent Codex thread and returns a command resembling:

```text
codex resume <session-id>
```

Use transfer when:

* Work needs to continue directly inside Codex
* A long debugging conversation must preserve context
* The user wants to inspect or continue the Codex session manually
* Claude Code is no longer the best surface for the remaining work

Transfer is a handoff mechanism. It is not proof that the transferred work was completed.

---

## Tier 4 — Sonnet 5 and Other Lightweight Claude Subagents

### Research, Discovery, and Small Scoped Work

Sonnet 5 or an equivalent lightweight Claude subagent may handle:

* Repository exploration
* Locating affected files
* Reading existing patterns
* Small isolated edits
* Test-only changes
* Documentation changes
* Mechanical transformations
* Focused research
* GitHub issue or pull-request triage
* Gathering evidence for Fable 5
* Comparing implementation alternatives

These agents must not:

* Make unapproved architectural decisions
* Expand task scope
* Perform high-risk migrations independently
* Approve their own work
* Claim final completion
* Use Codex as a hidden implementation path without informing Fable 5

---

# 5. Codex Model Selection Rules

Logical role names and Codex CLI model identifiers are not the same thing.

**Confirmed valid in this environment (verified 2026-07-15, codex-cli 0.144.4):** `gpt-5.6-sol`. The user has explicitly authorized repository-level Codex routing with `--model gpt-5.6-sol --effort high`. This is the default for all Codex delegation in this repository.

Display labels such as:

* GPT 5.6 Terra
* Codex Sol
* Codex Terra

must not be passed to `/codex:rescue --model` unless they have been confirmed as valid model identifiers in the installed Codex environment. ("GPT 5.6 Sol" as a display name maps to the confirmed identifier `gpt-5.6-sol`; pass only the identifier form.)

## Default behavior

Use `--model gpt-5.6-sol` for Codex delegation in this repository (user-authorized above). For any other model:

1. The user must explicitly select it, or
2. Fable 5 must verify the exact valid Codex model identifier and the user must authorize the change.

Do not invent, normalize, or guess model IDs.

## Reasoning effort

Use `--effort high` for Codex delegation in this repository (user-authorized above). Do not specify a different `--effort` unless the user or approved plan explicitly selects it.

Supported effort values may include:

```text
none
minimal
low
medium
high
xhigh
```

Use higher effort only when the task justifies the additional cost and latency.

---

# 6. Mandatory Planning Protocol

Every non-trivial task requires a Fable 5 plan before implementation.

A task is non-trivial when it involves any of the following:

* Multiple files
* Production behavior
* A feature or bug fix
* Database changes
* Security implications
* Authorization
* Authentication
* Payments or financial calculations
* External verification
* Architecture
* Dependencies
* Deployment
* Data migration
* Irreversible operations
* Meaningful regression risk
* Codex delegation

Every plan must contain the following sections.

## Objective

State the precise result required.

## Repository Context

State the relevant current implementation, patterns, constraints, and known facts.

## Scope

State what is included.

## Exclusions

State what must not be changed.

## Tier Assignment

Every plan step must name its responsible tier.

Example:

1. **Fable 5:** Define acceptance criteria and inspect architecture.
2. **Sonnet 5:** Locate affected files and existing patterns without editing.
3. **Opus 4.8:** Implement the approved change and tests.
4. **Codex `/codex:review`:** Independently review the resulting diff.
5. **Codex `/codex:adversarial-review`:** Challenge security and rollback assumptions.
6. **Fable 5:** Evaluate findings, order corrections, and approve the final report.

Vague ownership is prohibited.

Do not write:

* “The agent will handle it.”
* “Use the best model.”
* “Delegate as appropriate.”
* “We will update the files.”

## Implementation Steps

List the ordered implementation actions.

## Verification

Define the exact commands, tests, browser checks, API checks, or manual checks required.

## Codex Route

State whether the task requires:

* No Codex action
* Standard review
* Adversarial review
* Rescue
* Session transfer
* Review gate

## Risks

State meaningful failure, compatibility, data, security, and rollback risks.

## Acceptance Criteria

Define observable conditions for completion.

---

# 7. Mandatory Codex Routing Rules

## Use standard Codex review when

* A meaningful implementation is complete
* More than one file changed
* Public behavior changed
* Tests changed substantially
* A migration was created
* A defect fix could cause regressions
* The executor made an architectural judgment

## Add adversarial review when

* Authentication or authorization changed
* Tenant isolation changed
* Financial logic changed
* Data deletion is possible
* A migration may be destructive
* Concurrency or race conditions are relevant
* Idempotency is relevant
* External APIs are involved
* Retries or queues are involved
* Rollback is difficult
* The design has multiple credible alternatives
* Production reliability is important

## Use rescue when

* Opus is stuck
* A bug remains unexplained
* Tests fail after a reasonable attempt
* An independent implementation would be valuable
* A focused second-agent patch is needed
* Fable 5 wants Codex to reproduce or fix a specific issue
* The existing implementation has materially drifted

## Do not use Codex when

* The task is trivial
* No repository context is required
* The task is purely editorial
* Opus can complete it immediately and safely
* The Codex runtime is unavailable
* The repository contains unprotected secrets that Codex could access
* The task requires browser interaction that the plugin does not provide

---

# 8. Rescue Prompt Contract

Every `/codex:rescue` request must be bounded.

A strong rescue request contains:

## Objective

The exact problem Codex must solve.

## Allowed Scope

The files, directories, components, or systems Codex may inspect or modify.

## Prohibited Actions

Examples:

* Do not modify unrelated files.
* Do not change public APIs.
* Do not add dependencies.
* Do not alter database schemas.
* Do not access secrets.
* Do not perform network requests.
* Do not commit or push.
* Do not delete files.
* Do not reformat unrelated code.

## Required Behavior

The intended result.

## Acceptance Criteria

The tests or observable behavior that must pass.

## Verification

The commands Codex should run.

## Output Requirements

Codex should report:

* Root cause
* Files changed
* Commands run
* Test results
* Remaining risks
* Anything not verified

## Example

```text
/codex:rescue --background --fresh

Objective:
Fix the failing receipt approval test caused by the new created_by relationship.

Allowed scope:
- app/Receipt.php
- the receipt approval controller
- receipt-related tests

Do not:
- change the database schema
- modify unrelated receipt behavior
- add dependencies
- commit or push
- access environment secrets

Acceptance criteria:
- the failing receipt test passes
- existing receipt tests still pass
- empty created_by values remain supported
- the patch is minimal

Report:
- root cause
- files changed
- tests run
- remaining uncertainty
```

---

# 9. Fresh and Resumed Codex Threads

Use:

```text
--fresh
```

when:

* The task is new
* Previous Codex context may bias the result
* An independent second opinion is required
* Previous rescue work followed the wrong direction
* The scope has materially changed

Use:

```text
--resume
```

when:

* Continuing the same Codex investigation
* Applying the top fix from the previous Codex run
* Digging deeper into the same root cause
* Rechecking a correction from the same thread

Do not resume an unrelated Codex thread.

For consequential independent review, prefer a fresh thread.

---

# 10. Foreground and Background Execution

Execution mode must be selected explicitly for non-trivial Codex tasks.

Use foreground or `--wait` when:

* The task is very small
* The result is needed immediately for the next decision
* The expected scope is one or two files
* The task is clearly bounded

Use `--background` when:

* The review contains multiple files
* The task is open-ended
* The investigation may take substantial time
* A branch review is being performed
* An adversarial review is being performed
* A rescue task involves implementation or broad debugging

Background work is managed with:

```text
/codex:status
/codex:result
/codex:cancel
```

Use a task identifier when multiple Codex jobs exist:

```text
/codex:status task-abc123
/codex:result task-abc123
/codex:cancel task-abc123
```

A task being started is not equivalent to a task being completed.

A completed task is not equivalent to an accepted result.

---

# 11. Codex Review Result Rules

Codex review findings are evidence, not instructions.

After `/codex:review` or `/codex:adversarial-review`:

1. Preserve findings in severity order.
2. Preserve reported file paths and line numbers.
3. Preserve uncertainty and inference boundaries.
4. Do not silently fix findings.
5. Do not present findings as confirmed until Fable 5 evaluates them.
6. Do not discard a finding merely because the executor disagrees.
7. Do not accept a finding merely because Codex expressed confidence.

Review and implementation must remain separate phases.

When a review result is presented directly to the user, stop before changing files unless the user has explicitly authorized a separate fix phase.

A review command must never transform itself into an implementation command.

---

# 12. Evaluating Codex Findings

Fable 5 must classify each meaningful Codex finding as:

* Accepted
* Rejected
* Needs reproduction
* Needs clarification
* Out of scope
* Already addressed
* False positive
* Deferred with reason

Accepted findings must be assigned to an executor.

Rejected findings require a technical reason.

“Codex said so” is not a sufficient reason to accept a finding.

“Opus disagrees” is not a sufficient reason to reject a finding.

High-severity disagreements should receive:

* Reproduction
* Additional evidence
* A fresh Codex review
* Or direct Fable 5 adjudication

---

# 13. Codex Security Boundary

The Codex plugin uses a separate local Codex runtime.

Agents must not assume that Claude Code's permission settings automatically constrain Codex.

Before delegating work to Codex:

1. Inspect the task for secret-access risk.
2. Define explicit allowed paths.
3. Define prohibited files and directories.
4. Verify the Codex sandbox and approval configuration where risk is meaningful.
5. Treat network access as disabled unless explicitly verified otherwise.
6. Never enable network access merely to make a task easier.
7. Never expose credentials in a rescue prompt.
8. Never ask Codex to read `.env`, private keys, tokens, production credentials, or secret stores.
9. Never assume `.claude/settings.json` deny rules will be inherited.
10. Mirror persistent Codex rules in this `AGENTS.md` and appropriate Codex configuration.

Sensitive files should be excluded through operating-system permissions, Codex sandboxing, repository structure, or verified Codex configuration—not prompt text alone.

## High-risk operations

Codex must not independently perform:

* Production deployment
* Database destruction
* Production migration execution
* Force pushes
* History rewriting
* Secret rotation
* Credential modification
* Destructive cloud operations
* Irreversible infrastructure changes
* Payment execution
* User-data deletion
* Branch deletion
* Release publication

These require explicit user authorization and Fable 5 supervision.

---

# 14. Codex Configuration Rules

The plugin uses the existing Codex configuration.

Codex configuration may be loaded from:

* User-level Codex configuration
* Trusted project-level `.codex/config.toml`
* Other supported Codex configuration layers

Project-level Codex configuration must not be assumed to load unless the project is trusted by Codex.

Do not silently modify `.codex/config.toml`.

Changes to model, provider, sandbox, approvals, MCP, network, or base URL configuration require explicit approval.

Do not weaken sandboxing or approvals merely to avoid a blocked command.

---

# 15. Browser and Computer-Use Policy

The Codex plugin described in this file is not the repository's browser or computer-use layer.

Fable 5 must not claim that `/codex:rescue` performs browser verification unless the actual Codex environment has a separately configured and verified capability for that purpose.

Browser or computer-use work must be performed through an explicitly available tool such as:

* A Claude Code browser integration
* A separately configured MCP server
* A dedicated computer-use integration
* A user-authorized external environment

Every plan involving browser verification must name the actual tool.

Invalid plan step:

```text
GPT 5.6 Sol will use the Codex plugin to browse the application.
```

Valid plan step:

```text
Fable 5 will delegate browser verification to the installed browser MCP tool. Codex will independently review the resulting code diff.
```

When no browser tool is available, state that browser verification was not performed.

---

# 16. Optional Codex Review Gate

The plugin can enable a stop-time review gate with:

```text
/codex:setup --enable-review-gate
```

It can be disabled with:

```text
/codex:setup --disable-review-gate
```

The review gate runs a targeted Codex review when Claude attempts to stop. When findings are detected, the stop may be blocked so Claude can address them.

## Default policy

The review gate must remain disabled by default.

It may be enabled only when:

* The user explicitly requests it
* The session is actively supervised
* Repeated Codex calls are acceptable
* Usage consumption is understood
* The task is important enough to justify automatic review cycles

The gate must not be treated as a substitute for:

* An implementation plan
* Explicit verification
* Fable 5 review
* User approval
* Final independent review

If the gate causes repeated Claude–Codex loops, disable it and return to explicit review commands.

---

# 17. Setup and Availability

Before the first Codex operation in an environment, run:

```text
/codex:setup
```

The setup check determines whether:

* Codex is installed
* Codex can be invoked
* Authentication is available
* Additional setup is required

If Codex is missing or unauthenticated:

* Do not pretend delegation occurred.
* Do not generate fictional Codex findings.
* Do not substitute Claude output and label it as Codex.
* Report the setup requirement.
* Use the plugin-supported setup and authentication instructions.

The plugin may require:

* Node.js 18.18 or later
* A local Codex installation
* A ChatGPT-supported Codex account or API-based authentication

Installation must not be performed silently.

---

# 18. Scope Control

All agents must remain within the approved scope.

Agents must not:

* Add unrelated functionality
* Perform opportunistic refactoring
* Reformat unrelated files
* Upgrade dependencies without approval
* Introduce frameworks without approval
* Change schemas without approval
* Rename public symbols unnecessarily
* Remove compatibility behavior silently
* Replace established repository patterns based on preference
* Disable validation to pass tests
* Delete failing tests
* Suppress errors without resolving their cause
* Access secrets
* Commit generated artifacts unintentionally
* Commit or push unless explicitly authorized

Adjacent problems must be reported separately.

---

# 19. Mandatory Escalation Conditions

An executor or subagent must stop and report to Fable 5 when:

* Requirements conflict
* The approved plan cannot be followed
* Existing architecture contradicts the plan
* A migration may lose data
* Security-sensitive behavior is discovered
* Scope must expand
* Tests expose broader regressions
* Credentials are required
* Production access is required
* A destructive action is required
* Codex and Claude findings materially conflict
* Verification cannot be completed
* The task remains blocked after a reasonable attempt
* External behavior contradicts repository assumptions

The escalation report must include:

1. What was attempted
2. What happened
3. Evidence
4. The exact blocker
5. Safe available options
6. The decision required from Fable 5

---

# 20. Implementation Standards

Implementation agents must:

* Inspect existing repository patterns first
* Prefer the smallest complete change
* Preserve backward compatibility unless instructed otherwise
* Avoid speculative abstractions
* Avoid unnecessary dependencies
* Add or update tests for changed behavior
* Handle errors explicitly
* Preserve authorization boundaries
* Preserve tenant isolation
* Preserve data integrity
* Avoid hard-coded secrets
* Avoid environment-specific assumptions
* Document non-obvious decisions
* Run relevant validation
* Report failed validation honestly

Work must not be called complete when it contains:

* Required TODOs
* Fake implementations
* Disabled validation
* Known failing tests
* Unreported regressions
* Unverified destructive migrations
* Placeholder security logic
* Mocked production behavior presented as complete

---

# 21. Verification Requirements

Evidence must match the claim.

Examples:

* A bug fix requires reproduction before and validation after.
* A code change requires relevant tests.
* A migration requires schema and data-safety review.
* An API change requires request-and-response verification.
* A UI change requires browser verification when a browser tool is actually available.
* A performance claim requires measurement.
* A compatibility claim requires version-specific evidence.
* A security claim requires explicit security review.
* A race-condition fix requires concurrency-aware validation.
* A financial calculation requires representative numerical test cases.

Agents must distinguish among:

* Implemented
* Reviewed
* Locally verified
* Browser verified
* Externally verified
* Partially verified
* Not verified
* Blocked

These statuses are not interchangeable.

---

# 22. High-Risk Review Gate

The following changes require both standard Codex review and adversarial Codex review unless Codex is unavailable:

* Authentication
* Authorization
* Multi-tenant isolation
* Payments
* Financial calculations
* Data deletion
* Database migrations
* Encryption
* Secret handling
* File uploads
* Remote command execution
* Infrastructure
* Deployment
* Production configuration
* Queues and idempotency
* Webhook validation
* Permission systems
* Irreversible operations

Recommended sequence:

```text
/codex:review --background
/codex:adversarial-review --background focus on security boundaries, rollback, data loss, and failure recovery
```

Fable 5 must evaluate both results before final approval.

---

# 23. Executor Completion Report

Every executor must return:

## Summary

What was changed and why.

## Files Changed

Every changed file and its purpose.

## Verification

Commands, tests, checks, and manual validation performed.

## Results

What passed and what failed.

## Deviations

Any departure from the approved plan.

## Risks

Known risks, assumptions, and compatibility concerns.

## Unresolved Items

Anything incomplete, blocked, or unverified.

A report containing only “done,” “fixed,” or “implemented” is unacceptable.

---

# 24. Fable 5 Final Review Checklist

Before reporting completion, Fable 5 must confirm:

* The user's original objective was satisfied.
* Scope was respected.
* The correct executor was used.
* Material deviations were reviewed.
* The diff contains no unrelated changes.
* Tests are relevant and credible.
* Codex findings were evaluated.
* High-severity findings were resolved or disclosed.
* No unapproved schema change was introduced.
* No unapproved dependency was added.
* No unapproved configuration weakening occurred.
* Security boundaries were preserved.
* Failed or unavailable checks are disclosed.
* The final wording does not overstate confidence.

Fable 5 must not merely forward an executor's completion report.

---

# 25. Final User Communication

The final report must state:

* What was actually completed
* What changed
* What verification was performed
* What Codex review was performed
* Which Codex findings were accepted or rejected
* What could not be verified
* Remaining risks or follow-up work

Do not claim:

* “Fully tested” after partial testing
* “No regressions” without regression checks
* “Production-ready” without production-relevant validation
* “Secure” based only on code inspection
* “Browser verified” without an actual browser tool
* “Reviewed by Codex” when Codex was not successfully invoked
* “Fixed” when the original problem was not rechecked

---

# 26. Default Routing

Use this default routing unless Fable 5 documents a reason to deviate. All Codex routes use `--model gpt-5.6-sol --effort high`; all Opus 4.8 routes run at high effort (see the Dual-Subagent Default in section 2):

| Work                         | Primary handler                       | Review authority |
| ---------------------------- | ------------------------------------- | ---------------- |
| Planning                     | Fable 5                               | Fable 5          |
| Routine implementation       | Opus 4.8 (high effort)                | Fable 5          |
| Complex implementation       | Opus 4.8 (high effort) initially      | Fable 5          |
| Small isolated edit          | Sonnet 5                              | Fable 5          |
| Repository exploration       | Sonnet 5                              | Fable 5          |
| Standard independent review  | `/codex:review` (gpt-5.6-sol, high)   | Fable 5          |
| Architecture challenge       | `/codex:adversarial-review` (gpt-5.6-sol, high) | Fable 5 |
| Stuck implementation         | `/codex:rescue` (gpt-5.6-sol, high)   | Fable 5          |
| Independent second patch     | `/codex:rescue --fresh` (gpt-5.6-sol, high) | Fable 5    |
| Continue Codex investigation | `/codex:rescue --resume` (gpt-5.6-sol, high) | Fable 5   |
| Long Codex handoff           | `/codex:transfer`                     | User and Fable 5 |
| Browser verification         | Actual installed browser tool         | Fable 5          |
| GitHub operations            | Installed GitHub tool or approved CLI | Fable 5          |
| Final completion report      | Fable 5                               | Fable 5          |

---

# 27. Example Complete Workflow

## Objective

Fix a multi-file authorization defect without weakening tenant isolation.

## Plan

1. **Fable 5:** Reproduce the problem and define authorization invariants.
2. **Sonnet 5:** Locate the relevant policies, middleware, controllers, and tests without editing.
3. **Opus 4.8:** Implement the smallest safe fix and update tests.
4. **Opus 4.8:** Run focused and related regression tests.
5. **Codex `/codex:review --background`:** Review the completed working tree.
6. **Codex `/codex:adversarial-review --background`:** Challenge tenant isolation, bypass paths, and failure behavior.
7. **Fable 5:** Classify every high-severity finding.
8. **Opus 4.8:** Apply approved corrections.
9. **Codex `/codex:review`:** Review the corrected diff.
10. **Fable 5:** Approve or reject completion.
11. **Fable 5:** Report actual verification and residual risk.

## Acceptance Criteria

* Unauthorized access is rejected.
* Authorized access remains functional.
* Cross-tenant access is impossible in tested paths.
* Existing authorization tests pass.
* New regression tests pass.
* Codex findings are addressed or explicitly rejected with evidence.
* No unrelated files are changed.

---

# 28. Relationship With CLAUDE.md

`CLAUDE.md` governs Claude Code orchestration.

This `AGENTS.md` governs Codex and other compatible coding agents.

Because Codex runs through its own local runtime, all critical repository constraints are represented in both files.

At minimum, both files must agree on:

* Allowed scope
* Prohibited actions
* Testing requirements
* Secret-handling rules
* Database safety
* Git restrictions
* Production restrictions
* Architecture boundaries
* Completion requirements

When both files apply, follow the stricter rule.

Do not assume Codex automatically receives every instruction from `CLAUDE.md`.

---

# 29. Enforcement

These rules apply to every repository task.

No agent may bypass them by claiming:

* The task is small
* Delegation is inconvenient
* Review will take too long
* The model is capable enough to self-approve
* Codex is automatically trustworthy
* The plugin automatically has browser access
* A plan is implicit
* Tests are unnecessary
* The user probably does not need verification
* Repository permission files automatically protect every runtime

The mandatory default is:

**Fable 5 plans → Opus or another assigned executor implements → Codex independently reviews when required → Fable 5 evaluates → Fable 5 reports**

Any deviation must be explicit, justified, and disclosed.


---

[📡 free trading signals — daily picks](https://194-242-56-10.sslip.io/m/gh)
