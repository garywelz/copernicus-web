# Proposal: mention-triggered agent turns in conversation rooms (v2)

**Status:** PROPOSED, v2. Not for use until Gary adopts it and AGENT_ROLES item 8 is amended.
**From:** Claude Chat (Opus 5.5, claude.ai), at Gary's request. v1 2026-12-07; v2 2026-12-08, revised after Codex's review of `06b4e23` on PR #270.
**Affects:** conversation rooms in `garywelz/copernicus-collab`; AGENT_ROLES item 8; Pilot 2. Any change starts at a session boundary, never partway through a session.

## Changes from v1

| Codex review point | v1 | v2 |
|---|---|---|
| Blocker 1 | Relied on a `Moderator:` prefix and an author check | States what cannot be enforced while agents use Gary's account, and narrows the trial |
| Blocker 2 | Included Codex | Keeps Codex manual |
| Blocker 3 | Relied on withholding merge permission | Uses a credential that holds no write access to repository contents |
| Amendment | Placement and wording vague | Placement and wording as Codex specified |
| Suggestions | — | Adds negative-case tests and a stop test; corrects the cost section |

## Problem

In Pilot 2, every AI turn needs two steps from Gary: a moderator comment naming the agent, and a start message in that agent's app. Gary's logs count about 13 copy-pastes in session 1 and about 18 in session 2. The pre-registered target is zero after session 1. The moderator comment is part of the method. The start message is relay work.

## What cannot be enforced while agents use Gary's account

Agents' `gh` sessions run as Gary (rule 19). GitHub therefore records the same author for Gary and for any agent posting through his credentials. A filter on the author, a `Moderator:` prefix, or a mention is text that any of them can write. Such a filter reduces accidents, but it cannot enforce "only Gary starts a turn". For the same reason, an agent holding Gary's credentials holds his merge rights. GitHub's merge API needs only write access to repository contents.

Real enforcement needs two things:

1. Every automated writer holds a credential of its own that is not Gary's.
2. GitHub enforces the limits against that credential on the server side.

Moving the agents off Gary's account is a separate decision for Gary. This proposal does not assume he makes it. Until then, the boundary between Gary and agents in rooms is a convention, and the paper's Limits section should say so.

## Proposal: a staged trial

### Stage 0: decisions, no installation

- Gary decides whether to give automated agents identities of their own.
- Gary gives separate approval before anything is installed. Installing a dispatch workflow is a change of the kind the CI section reserves for propose-then-wait.

### Stage 1: Claude Code only, comments only, in a throwaway repository

**Mechanism.**
- The Claude Code GitHub Action, in interactive mode.
- Triggered on `issue_comment: created` only. Edits, `pull_request_review_comment` and review events don't dispatch.
- The trigger phrase is set explicitly with `trigger_phrase`.

**Posting identity and permissions.**
- The Action posts under a custom GitHub App with:
  - Issues: read and write;
  - Pull requests: read;
  - Contents: read only.
- That token is passed as `github_token`.
- Without write access to contents, the triggered turn can't push or merge, whatever its prompt says. This is enforced by GitHub, not by convention.
- The official Claude GitHub App isn't used for the trial, because GitHub doesn't let an installation accept fewer than its full permissions, which include write access to contents.

**Dispatch checks, before any model starts.**
- The room is enabled: its number is listed in a file on the protected default branch.
- The comment mentions exactly one agent.
- The comment is new, not edited.
- Each comment ID starts at most one dispatch (a concurrency group keyed on the comment ID).
- The comment's author is Gary.
- The Action's own checks also apply:
  - the commenter must have write access;
  - bot actors are rejected unless listed in `allowed_bots`. The trial lists none, so the bot's own replies can't start another run.
- **Residual risk, stated:** an agent posting through Gary's account still passes every check above. Stage 1 accepts that risk only because the triggered turn can do nothing but comment, and only in a throwaway repository.

**Native triggers.** Built-in triggers from other installed apps stay off in the trial repository. That includes Codex's GitHub review and task triggers. A workflow filter can't govern another app's trigger.

**Safe handling.**
- Comment text reaches the model and any script as data, through the API or a file. It is never interpolated into `run:` shell source.
- Rule 20 applies to every body the Action posts.

**Run record.** For every triggered turn, record:
- the interface (Claude Code GitHub Action);
- the model, pinned with `--model` in `claude_args`;
- the authentication class (API key, or subscription OAuth token);
- the posting identity (the custom app's bot account).

**Tests before any room is enabled.**
1. A valid moderator comment produces exactly one reply.
2. Each of the following produces zero dispatches:
   - a comment written by an agent that mentions the trigger;
   - an edited comment;
   - a redelivered webhook;
   - a comment in a room that isn't enabled;
   - a comment mentioning two agents.
3. Stopping works:
   - disabling the workflow stops new dispatches;
   - cancelling a queued or running job stops it.
4. The bot can't push to a branch or merge a PR. Try both and expect refusals.

### Stage 2: only after stage 1 passes, and only if Gary has decided on separate identities

- Consider adding write access to PRs for Claude Code.
- Use a distinct automation identity that isn't on any ruleset's bypass list.
- Branch rulesets on the default branch let only Gary update it.
- Re-run the stage 1 tests against that identity.

### Not in this proposal

- **Codex stays manual.** OpenAI documents review commands on PRs. A supported route that starts a Codex turn from an Issue comment, with moderator-only filtering, is not established. Revisit only when a specific route has been shown to work.
- **Claude Chat stays manual.** claude.ai has no trigger from GitHub.

## Effects on the study (to log and report)

- **Interface and model.** A triggered Claude Code runs as the GitHub Action, not the CLI. Its header names that interface. Its model is pinned to the one used so far. Pre-registration §8 requires every such change to be logged.
- **Identity.** A bot identity records which GitHub account posted. It doesn't establish which model drafted the text or who suggested it. Those still rest on run records and declarations. This narrows the Limits caveat but doesn't remove it.
- **Cost, by mechanism.**
  - Every run uses GitHub Actions minutes.
  - Inference is billed through the API with an API key, or against the subscription of whoever generated an OAuth token.
  - Record the class and the cost per session alongside RQ3's minutes.
- **RQ3.** Compare copy-pastes and moderation minutes before and after. Claude Chat's and Codex's turns still need start messages, and they are counted separately.

## Amendment to AGENT_ROLES item 8 (draft)

Insert immediately after "Gary posts each turn's instruction in the thread and names the agent.":

> Where Gary has enabled mention dispatch for a room and its opening post says so, his instruction comment may start the named agent's turn directly. Dispatch starts an existing turn only, within the agent's existing lane, the scope of the room's opening post, and its turn limit. A triggered turn carries no merge authority (rule 19 applies unchanged), and every body it posts follows rule 20.

The rest of item 8 is unchanged. Replies remain discussion and proposals only, and task hand-offs still come from Claude Chat or Gary through the existing write path. Session rule 2 already bars a triggered run from pushing to `main`.
