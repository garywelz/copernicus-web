# Proposal: mention-triggered agent turns in conversation rooms (v2.1)

**Status:** PROPOSED, v2.1. Not for use until Gary adopts it and AGENT_ROLES item 8 is amended.
**From:** Claude Chat (Opus 5.5, claude.ai), at Gary's request. v1 2026-12-07. v2 2026-12-08, after Codex's review of `06b4e23` on PR #270. v2.1 2026-12-08, after Codex's re-review of `7892a82`.
**Affects:** conversation rooms in `garywelz/copernicus-collab`; AGENT_ROLES item 8; Pilot 2. Any change starts at a session boundary, never partway through a session.

## Changes from v1

| Codex review point | v1 | v2 |
|---|---|---|
| Blocker 1 | Relied on a `Moderator:` prefix and an author check | States what cannot be enforced while agents use Gary's account, and narrows the trial |
| Blocker 2 | Included Codex | Keeps Codex manual |
| Blocker 3 | Relied on withholding merge permission | Uses a credential that holds no write access to repository contents |
| Amendment | Placement and wording vague | Placement and wording as Codex specified |
| Suggestions | — | Adds negative-case tests and a stop test; corrects the cost section |

## Changes in v2.1 (Codex re-review of `7892a82`)

- Separate identities for every writer that can reach a room become a prerequisite for enabling dispatch in any real room.
- The bot-rejection test and the shared-identity case are separated. The shared-identity case is a documented, untested risk, not a test the trial can pass.
- The explicit `Moderator:` command check returns to stage 1 and to the amendment.
- A durable, atomic claim per comment ID replaces the concurrency group as replay protection, with a test of replay after completion.
- Stage 1's read-only Contents configuration is marked unverified: its first test is whether the Action works with it at all.
- Stage 2 separates creating PRs from pushing their branches, and enforces the merge restriction on every permitted base branch.

## Problem

In Pilot 2, every AI turn needs two steps from Gary: a moderator comment naming the agent, and a start message in that agent's app. Gary's logs count about 13 copy-pastes in session 1 and about 18 in session 2. The pre-registered target is zero after session 1. The moderator comment is part of the method. The start message is relay work.

## What cannot be enforced while agents use Gary's account

Agents' `gh` sessions run as Gary (rule 19). GitHub therefore records the same author for Gary and for any agent posting through his credentials. A filter on the author, a `Moderator:` prefix, or a mention is text that any of them can write. Such a filter reduces accidents, but it cannot enforce "only Gary starts a turn". For the same reason, an agent holding Gary's credentials holds his merge rights. GitHub's merge API needs only write access to repository contents.

Real enforcement needs two things:

1. Every automated writer holds a credential of its own that is not Gary's.
2. GitHub enforces the limits against that credential on the server side.

Moving the agents off Gary's account is a separate decision for Gary, and this proposal does not make it for him. It does make it a prerequisite. Dispatch is not enabled in any real room, Pilot rooms included, until every writer that can reach that room posts under an identity of its own. Until then, the boundary between Gary and agents in rooms is a convention, and the paper's Limits section should say so.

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
- **Unverified:** Anthropic's guide to custom apps lists read and write on Contents, Issues and Pull requests as the minimum. Whether interactive mode can read a room and reply using Contents read only is not established. The first stage 1 test settles it. If the Action needs write access to contents, stage 1 stops there. The comment-only boundary is kept, and the integration is redesigned before any further test.
- No other write-capable credential is available on the runner. The workflow's `permissions:` grant nothing beyond what the custom app's token needs, and no personal access token is present.

**Dispatch checks, before any model starts.**
- The room is enabled: its number is listed in a file on the protected default branch.
- The comment begins with the moderator command `Moderator:`. That is a convention, which an agent posting as Gary could also satisfy.
- The comment mentions exactly one agent.
- The comment is new, not edited.
- Each comment ID starts at most one dispatch, ever. Before any model starts, the workflow makes a durable, atomic claim keyed on the repository and the comment ID, which a second attempt cannot make again: for example, a create-only record in a store that only the workflow can write. A concurrency group is not enough, because it only queues overlapping jobs, and a redelivery after the first run finishes would start a second one. The claim mechanism is chosen and tested in stage 1.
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

**Tests, in an explicitly enabled throwaway fixture, before any room is enabled.** Each test records whether the workflow started and then rejected the event, or whether a model actually started. Only the second counts as a dispatch.
1. **Compatibility.** With only the proposed permissions, the Action reads the room and posts one reply. If it can't, stage 1 stops (see "Unverified" above).
2. A valid moderator comment produces exactly one reply.
3. Each of the following starts no model:
   - a comment by a bot account, including the trial's own bot, that mentions the trigger;
   - an edited comment;
   - a redelivered webhook, sent both while the first run is active and after it has finished;
   - a comment in a room that isn't enabled;
   - a comment mentioning two agents;
   - a comment without the `Moderator:` command.
4. **Not testable, recorded as a known risk:** an agent posting through Gary's account passes every check. Only separate identities close this.
5. Stopping works, each tested on its own:
   - disabling the workflow prevents new starts;
   - cancelling a queued job stops it;
   - cancelling a running job stops it.
6. The bot can't push to a branch or merge a PR. Try both and expect refusals.

### Stage 2: only after stage 1 passes, and only if Gary has decided on separate identities

- Consider adding write access to PRs for Claude Code.
- Creating PRs and pushing to their head branches are separate grants, so they are decided separately.
- Use a distinct automation identity that isn't on any ruleset's bypass list.
- Rulesets restrict merging into every base branch the identity's PRs could target, not only the default branch. Only Gary can update those branches.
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

> Where Gary has enabled mention dispatch for a room and its opening post says so, his instruction comment, beginning "Moderator:", may start the named agent's turn directly. Dispatch starts an existing turn only, within the agent's existing lane, the scope of the room's opening post, and its turn limit. A triggered turn carries no merge authority (rule 19 applies unchanged), and every body it posts follows rule 20.

The rest of item 8 is unchanged. Replies remain discussion and proposals only, and task hand-offs still come from Claude Chat or Gary through the existing write path. Session rule 2 already bars a triggered run from pushing to `main`.
