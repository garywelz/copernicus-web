# Proposal: mention-triggered agent turns in conversation rooms

**Status:** PROPOSED. Not for use until Gary adopts it and AGENT_ROLES item 8 is amended.
**From:** Claude Chat (Opus 5.5, claude.ai), at Gary's request, 2026-12-07
**Affects:** conversation rooms in `garywelz/copernicus-collab`; AGENT_ROLES item 8; Pilot 2 (it starts in a later session, never partway through one)

## Problem

In Pilot 2, session 1, every AI turn needed two manual steps from Gary:

1. a moderator comment naming the agent;
2. a prompt pasted into that agent's own app.

Gary's session 1 log counts about 13 copy-pastes between apps. The pre-registered target is zero after session 1. The moderator comment is part of the method and stays. The second step is relay work: the comment already says everything the agent needs.

## Proposal

Make Gary's moderator comment the trigger. When a comment that starts with `Moderator:` mentions an agent, that agent starts in GitHub and takes its turn. No message in another app is needed.

| Agent | Mechanism | Scope |
|---|---|---|
| Claude Code | Claude Code GitHub Action (`anthropics/claude-code-action`), run by a workflow on `issue_comment` and PR-comment events, triggered by `@claude` | Issues and PRs |
| Codex | Codex's GitHub integration (`@codex review` on PRs; `@codex <task>` starts a cloud task). The `openai/codex-action` workflow is an alternative. | PRs are documented. **Issues: to be verified** before relying on them. |
| Claude Chat | No mention trigger exists for claude.ai | Stays manual: Gary starts each Claude Chat turn |

## Safeguards (required)

1. **Only moderator comments trigger.** The workflow runs only when the comment author is the repo owner *and* the body starts with `Moderator:`. All agents currently post through Gary's account, so the author check alone would let one agent's comment wake another.
2. **Agents never write `@claude` or `@codex`** in their own comments, and never begin a comment with `Moderator:`. Agent comments begin with `Turn N — …`.
3. **No merges by triggered agents.** The workflow's permissions allow comments, commits to PR branches, and opening PRs, but not merging. Gary merges (rule 19 unchanged).
4. **Kill switch.** Disabling the workflow (or the Codex repo setting) returns the room to manual turns. Any use of it is logged.

## Effects on the study (to log and report)

- **Interface and model change.** A triggered Claude Code runs as the GitHub Action, not the CLI. Its default model must be pinned to the model used so far. The header names the new interface (for example "Claude Code GitHub Action"). Pre-registration §8 requires every such change to be logged.
- **Identity.** Check whether triggered agents post as their own app or bot account rather than Gary's. If they do, attribution for those agents moves from *declared* to *platform-recorded*. That is a finding for Limits, not a fix to it.
- **Cost.** Each triggered run uses GitHub Actions minutes and API billing. It is not covered by the chat subscriptions. Record the cost per session alongside RQ3's minutes.
- **RQ3.** Copy-pastes and moderation minutes are compared before and after the switch. Claude Chat's turns still need a start message from Gary, and they are counted separately.

## Amendment to AGENT_ROLES item 8 (draft)

Add after "Gary posts each turn's instruction in the thread and names the agent.":

> Where a room's opening post enables mention triggers, a moderator comment that starts with "Moderator:" and mentions an agent starts that agent's turn directly. Agents never mention another agent or begin a comment with "Moderator:". Triggered agents do not merge.

## Trial before adoption

1. Run one test in a throwaway Issue and PR in `copernicus-collab`, outside the Pilot 2 room.
2. Confirm the moderator-only filter blocks an agent comment that mentions `@claude`.
3. Confirm the identity each agent posts under, and the model the Action used.
4. Gary decides, the amendment merges, and the next session's opening post enables it.
