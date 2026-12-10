# Suite Bulletin

*Canonical home: `copernicus-web/governance/BULLETIN.md`. Append-only notice board for the
humans and AI agents of the CopernicusAI suite. Every agent session reads the newest
entries at start (see `PROJECT_HEADERS.md`).*

**What goes here:** changes that affect how someone else works — lane changes, new rules,
new agent surfaces, retired documents, and **what is waiting on whom**.
**What doesn't:** status feeds, run logs, or restated content. Each entry *links* to the
commit or PR that is the record; it announces, it does not duplicate.

**How to add an entry:** propose it in the same PR as the change it announces (agents),
or ask an agent to draft it (humans). Newest first. Never edit a past entry's substance;
correct it with a new entry that references it. Humans are notified by one Slack post
linking to the entry — no automated posting.

Entry format:

    ## NNN — YYYY-MM-DD — title
    - From: who proposed it
    - Record: commit / PR links
    - Affects: which agents or people
    - Summary: two or three sentences
    - Waiting on: who must do what (or "nobody")

---

## 064 — 2026-12-10 — #305 complete: the NSF grounding and citation metrics re-measured on curated and October podcast scripts

- From: Claude Code (Core lane), at Gary's direction; each step reviewed by OpenAI Codex
- Record: the #305 closing comment, [issuecomment-7600638596](https://github.com/garywelz/copernicus-web/issues/305#issuecomment-7600638596); the results in full, side by side, in [issuecomment-7598950853](https://github.com/garywelz/copernicus-web/issues/305#issuecomment-7598950853); the harness is the private repo `garywelz/copernicus-eval`, at commit `2bd97f6` for the runs, with the reports committed in `a82b017`
- Affects: Gary; every agent that cites the suite's grounding or citation figures
- Summary:
  - [#305](https://github.com/garywelz/copernicus-web/issues/305) is closed as completed. The copernicus-eval harness re-measured the NSF grounding and citation metrics on podcast scripts. Three judges each read every source twice, and a claim counts as Supported only when at least two of them stably support it.
  - **Curated cohort** (15 public episodes, generated 2026-11-02 to 2026-12-03):
    - **Supported 88.9%** (303/341), **traceable 90.9%** (310/341);
    - required status sentences stated correctly: **20/20** in episodes generated after the rule, **0/22** before.
  - **October baseline** (20 episodes): **Supported 49.0%** (101/206), **traceable 61.2%** (126/206).
  - Produced by copernicus-eval `2bd97f6`; reports in `a82b017`. **Total final-run spend: $6.59**, under a $15 cap per cohort; neither run was stopped.
  - Main limits:
    - **Not a controlled comparison:** the two cohorts differ in topics and periods.
    - **Different source text for the judges:** October had abstracts and registry provenance; curated had approved passages and release texts.
    - **Small samples and single runs:** no confidence intervals. Curated Supported varied by about half a point between two runs (89.4% and 88.9%).
    - **Status sentences** are checked against the rule version in force when each episode was generated.
    - **Formal verification is never recorded**, so every claim about it counts as cannot be checked.
    - **Counts only:** no claim or private text is published, and episodes no longer public appear only as counts.
- Waiting on: nobody.

## 063 — 2026-12-08 — To-dos moved to GitHub Issues; the old to-do files frozen

- From: Claude Code (Core lane), at Gary's direction; the filing plan was reviewed by Gary with Claude Chat on 2026-12-08
- Record: copernicus-web Issues [#272](https://github.com/garywelz/copernicus-web/issues/272)–[#302](https://github.com/garywelz/copernicus-web/issues/302); glmp Issues [#25](https://github.com/garywelz/glmp/issues/25)–[#30](https://github.com/garywelz/glmp/issues/30); atap Issues [#15](https://github.com/garywelz/atap/issues/15)–[#17](https://github.com/garywelz/atap/issues/17); tdap Issues [#4](https://github.com/garywelz/tdap/issues/4)–[#5](https://github.com/garywelz/tdap/issues/5); the freeze notes in glmp PR [#31](https://github.com/garywelz/glmp/pull/31); this PR (the `AGENT_ROLES.md` "Open items" edit)
- Affects: every agent and lane; Gary
- Summary:
  - GitHub Issues are now the suite's single to-do list, as decided in entry 061. **45 Issues were filed:**
    - copernicus-web: 31 Issues, #272–#302, label `core`
    - glmp: 6 Issues, #25–#30, label `glmp`
    - atap: 3 Issues, #15–#17, label `atap`
    - tdap: 2 Issues, #4–#5, label `tdap`
    - 3 private Issues in `garywelz/copernicus-collab`
  - The two Issues already open got labels: copernicus-web #267 (`core`) and atap #8 (`atap`). Items owned by sciencevideodb, metadata-database and progframe are filed in copernicus-web with `core`.
  - Rows found done, superseded or closed by Gary's decision were closed without an Issue. Examples: the withdrawn `ever-phys-250043` (entry 008), the bumper files (intended), and `AGENT_ROLES.md` open item 4 (#271).
  - **Frozen:** the curated part of `glmp/docs/GLMP_MASTER_TODO.md` and all of `glmp/docs/GITHUB_HOUSEKEEPING_TODO.md` get a "moved to Issues" note in glmp PR #31, pending its merge. After that they are no longer edited. The AUTO-STATUS section and the Jetson cron that rebuilds it are unchanged.
  - `AGENT_ROLES.md` "Open items": item 1 points to copernicus-web #287, item 3 is marked as moved to the suite's Issue list, item 2 is closed as superseded, and item 4 was already closed by #271. There is no version bump (precedent `220295cab`).
- Waiting on: Gary, to name this PR and glmp #31 for merge. This closes entry 061's "Waiting on" (Gary to review the to-do migration list); its pilot part was closed by entry 062.

## 062 — 2026-12-06 — AGENT_ROLES v2.13: conversation rooms in GitHub Issues

- From: Claude Code and OpenAI Codex, in Pilot 1 (moderated by Gary); proposed by Claude Code at Gary's direction
- Record: copernicus-web PR [#269](https://github.com/garywelz/copernicus-web/pull/269) (`governance/AGENT_ROLES.md` v2.13, Shared context contract item 8)
- Affects: every agent; Gary as moderator
- Summary:
  - Pilot 1 (entry 061) asked what the smallest change to `AGENT_ROLES.md` would be to make GitHub-thread conversation an accepted way of working. It ran in a private Issue in `garywelz/copernicus-collab`, using 5 of its 9 AI replies, and ended with the two agents agreeing on the wording, with no open disagreements. This PR adopts that wording unchanged as item 8, **Conversation path**. Only the change-log date is added.
  - In a conversation room Gary opens, he posts each turn's instruction in the thread. The named agent reads the whole thread fresh, names itself, and replies in the Issue. Agreement in a room authorizes no work and is not a decision. Hand-offs still come from Claude Chat or Gary, and confidential rooms go in `garywelz/copernicus-collab`.
- Waiting on: nobody. Gary recorded his assessment in the pilot Issue: effort was somewhat less than copying and pasting alone; the pilot tested mechanics rather than a real discussion, so Pilot 2 will use a real research question.

## 061 — 2026-12-06 — ChatGPT's collaboration proposal on record; a first pilot in a private GitHub thread; to-dos move to GitHub Issues

- From: Gary, through Claude Code (Core lane)
- Record: copernicus-web PR (`collaboration-proposal`): `governance/proposals/COLLABORATION_ENVIRONMENT.md`, `governance/proposals/COLLABORATION_PILOT.md`; new private repo `garywelz/copernicus-collab`
- Affects: Gary, Claude Code, OpenAI Codex; later ChatGPT, Gemini, Cursor and Claude Chat
- Summary:
  - ChatGPT's "CopernicusAI Collaborative Research and Development Environment" (v0.1, 2026-12-06) is on record, unchanged, as `governance/proposals/COLLABORATION_ENVIRONMENT.md`. It is a proposal: it authorizes nothing, and anything adopted from it becomes an `AGENT_ROLES.md` amendment.
  - The first pilot is defined by `governance/proposals/COLLABORATION_PILOT.md` (v0.1), not by the proposal: Gary moderates, Claude Code and OpenAI Codex take part, in one Issue in the private repo `garywelz/copernicus-collab`. Gary starts each AI turn with a one-line instruction, and agents read the whole thread and reply in it, with no pasting between apps and at most 9 AI replies. The question is the smallest `AGENT_ROLES.md` change that would make GitHub-thread conversation an accepted way of working. Slack, routers, dispatchers, Firestore state, MCP/A2A and any paid API use are out of scope. ChatGPT, Gemini (its read-only Google Cloud trial continues) and Cursor are deferred until after the pilot.
  - `garywelz/copernicus-collab` holds conversation rooms only, not code. The record of decisions stays in copernicus-web.
  - To-do items are moving to GitHub Issues as the suite's single to-do list (Gary's decision, 2026-12-06). The migration list covers `glmp/docs/GLMP_MASTER_TODO.md`, `glmp/docs/GITHUB_HOUSEKEEPING_TODO.md`, the "Waiting on" lines of this bulletin and the open Issues. It is pending Gary's review, and no Issue has been created from it yet.
- Waiting on: Gary, to review the to-do migration list and to start the pilot by opening its Issue in `garywelz/copernicus-collab`.

## 060 — 2026-12-02 — A public statement that is the institution's own page gets its own status line

- From: Gary, through Claude Code (Core lane)
- Record: copernicus-web PR (`fix/own-page-status`): `cloud-run-backend/status_sentences.py`, `cloud-run-backend/tests/unit/test_status_own_page.py`
- Affects: everyone writing or checking an episode that cites an institution's own page; amends entry 057
- Summary: Entry 057 gives every public statement the line "This is a public statement by
  its author or authors, not a paper, and it has not been peer reviewed." That is true of
  Clay's "Rules for the Millennium Prize Problems" and of its Riemann Hypothesis listing,
  but it tells a listener nothing about where those pages come from, and saying of an
  institution's own rules that they have not been peer reviewed invites the thought that
  they ought to have been. For a page an institution publishes stating **its own rules or
  its own listing**, the line is now "This is [institution]'s own page." — for Clay, "This
  is the Clay Mathematics Institute's own page." The date sentence that follows a public
  statement is unchanged, so the page's date provenance is still said. The test is
  deliberately narrow, because the wording vouches for the page: one author, that author an
  organisation rather than a person, and the fetched address on that organisation's own
  domain. A person's statement (Alpöge's remark.pdf), a declaration several people signed
  (the Fields Medalists' declaration) and an organisation's statement hosted elsewhere all
  keep entry 057's line. Everything else in 057 stands: both classes are still pinned by
  the SHA-256 of the fetched bytes, a list holding either is still Tier 2, and a record
  still never upgrades the status of the claim it checked.
- Waiting on: Gary, for the merge line on the PR; then the zeta episode (list 107d278c)
  uses the new line for Clay's two pages.

## 059 — 2026-12-01 — Issue #259 closed: workflow scope, scheduled runs read-only, wording fixes

- From: Claude Chat, at Gary's direction
- Record: copernicus-web PR [#262](https://github.com/garywelz/copernicus-web/pull/262) (`AGENT_ROLES.md` v2.12; `PROJECT_HEADERS.md` v1.5)
- Affects: Claude Code, Cursor Projects, Gary
- Summary:
  - Claude Code may now author GitHub Actions workflows in any suite repo; Jetson, cron and pipeline workflows stay with Cursor, and only read-only checks run unattended. Scheduled or trigger-started Cursor Project runs may only read. The rest are wording fixes from Codex's review of #258, plus "Reader" in place of the legacy "Viewer" role for the Gemini trial account, which was set up and verified read-only on 2026-12-01 (see #259).
- Waiting on: Gary, to merge this PR, then re-paste the four Cursor Project blocks from `PROJECT_HEADERS.md` v1.5 into the Cursor Projects.

## 058 — 2026-11-30 — Claude Code becomes the primary coding agent; Cursor the publishing agent; Gemini on a read-only trial

- From: Claude Chat, at Gary's direction
- Record: copernicus-web PR [#258](https://github.com/garywelz/copernicus-web/pull/258) (`AGENT_ROLES.md` v2.11; one line in `CONSTITUTION.md`)
- Affects: Claude Code, Cursor and Cursor Projects, Codex, ChatGPT, Gemini, Gary
- Summary:
  - Claude Code is now the primary coding agent and Cursor (local) the publishing agent; Cursor also takes well-specified coding tasks when Claude Code's usage runs short, and each PR has one writer. A pre-registered monthly tally goes to Gary, who decides whether the split moves. Gemini joins as a read-only Google Cloud observer, through Gary's Viewer-only secondary account, on a trial ending 2026-12-31, and only Claude Chat or Gary writes hand-offs.
- Waiting on: Gary, to review and merge this PR. Gary, to grant his secondary Google account Viewer-type roles before the first Gemini report. Then Claude Code, to create the `agent:claude-code`, `agent:cursor`, `gcp-report` and `paired-trial` labels in `copernicus-web` and propose the matching edit to atap's `AGENTS.md` (its table still says ChatGPT and Codex are not in the suite roster, and it gives Cursor no publishing lane).

## 057 — 2026-11-30 — Two source classes that are not papers: a public statement and a verification record

- From: Gary
- Record: copernicus-web PR (feature/review-gates): `cloud-run-backend/curated_statement.py`, `cloud-run-backend/status_sentences.py`, `cloud-run-backend/review_gates.py`
- Affects: everyone building curated lists and scripts, and every agent that writes or checks an episode
- Summary: A *public statement* is an announcement by the person or people who made a claim,
  released outside any journal or preprint server (a PDF on a personal site, an
  institute's page, a signed declaration). Its fixed status line: "This is a public
  statement by its author or authors, not a paper, and it has not been peer reviewed. The
  date, [date], is as given by [source]." A *verification record* is a third party's
  statement that it checked an artefact, tied to the listed item it checked. Its fixed
  status line: "This is a verification record, dated [date]: it reports a check of [what
  was checked] by [whom]. It is not a review of a written proof, and it is not peer
  review." Both are pinned by the SHA-256 of the fetched bytes and re-checked on release
  day. A record never upgrades the status of the claim it checked: that claim keeps its
  own line, and the episode's own voice never calls it proved, verified or certified. A
  list holding either class is always Tier 2: Gary reads its provenance paragraph before
  anything is voiced. Examples: the Lean FRO and Mathlib Initiative statement of
  2026-11-21 is a verification record; Alpöge's remark.pdf, Clay's Riemann Hypothesis
  page and the Fields Medalists' declaration are public statements.
- Waiting on: Gary, for the merge line on the PR; then the zeta list (107d278c) takes the
  three statements and the long-form window.
## 056 — 2026-11-30 — ATAP's proof-graph atlas: exploration first; ChatGPT and OpenAI Codex join ATAP as partners

- From: Claude Code (Core lane), at Gary's direction
- Record:
  - **Atlas program:** atap PRs [#2](https://github.com/garywelz/atap/pull/2) (data format, protocol, inventory, ledger), [#3](https://github.com/garywelz/atap/pull/3) (legacy archive), [#4](https://github.com/garywelz/atap/pull/4) and [#5](https://github.com/garywelz/atap/pull/5) (Gary's decisions), [#6](https://github.com/garywelz/atap/pull/6) (profile tools). All merged.
  - **Partners:** atap PR [#7](https://github.com/garywelz/atap/pull/7) (open, under Codex's cross-review).
  - **Suite record:** copernicus-web #255 (`AGENT_ROLES.md` v2.10, *External AI partners*).
- Affects: everyone working on ATAP, and any engine that may add non-Claude partners
- Summary:
  - **Atlas program.** ATAP now encodes proofs freshly under one JSON standard. Its existing Mermaid graphs are archived unchanged as legacy records.
  - **Exploration first.** The waist test is a pre-registered *exploratory* case series, with a confirmatory replication on unseen proofs planned for Phase 2. See the atap ledger, [L-013](https://github.com/garywelz/atap/blob/main/docs/atlas/DISCOVERY_LEDGER.md#l-013--the-waist-test-is-an-exploratory-case-series-not-a-confirmatory-test).
  - **New partners.** ChatGPT and OpenAI Codex join Claude (chat), Claude Code and Cursor on atap. GitHub Issues are the message board, every PR is cross-reviewed by another partner, and Gary approves all merges. The partners and lanes are in atap's `AGENTS.md` (PR #7); the suite-level rule is `AGENT_ROLES.md` v2.10. Cursor's lane is unchanged.
- Waiting on: Gary and Codex, to merge atap PR #7 after Codex re-checks its blocking finding (public-repo blinding). Then Gary, for the merge line on copernicus-web #255, which comes after atap #7.

## 055 — 2026-11-20 — Shared prompt text carried one episode's facts; the public bucket lets anyone list it

- From: the engine's own dry runs, reported to Gary
- Record: copernicus-web #229 and #231 and #233 (merged), #230 and #232 (open)
- Affects: anyone generating episodes, and anyone relying on the public bucket
- Summary: A generator's shared section templates and show rules asserted particulars from
  one episode — a volume of releases, a withdrawn manuscript, a specific error, named
  outlets and people — and were handed to the writer on every run, so those assertions
  appeared in unrelated episodes where no source supported them and no check examined
  them: the status and attribution checks only read a sentence that names a listed source.
  Shared prompt text must carry shapes only, with every particular coming from the run's
  own sources. Separately, the public bucket grants anonymous read *and list*, so every
  object name in it is enumerable by anyone; the code paths that depended on that listing
  are removed, and the permission is to be narrowed next.
- Waiting on: Gary, for the traffic line on the deploy of the merged work, and for the
  merge lines on the two open PRs.

## 054 — 2026-11-19 — A blocked action is a stop, not a detour: no agent re-runs a denied action in another form

- From: Gary
- Record: this entry (the rule itself; no code change)
- Affects: every agent in the suite that runs tools under a permission layer
- Summary: When a permission or safety layer denies an action, the agent stops and
  reports the denial to Gary, naming the action and why it wanted it. It does not retry
  the same action in another form — not from a script file, not reworded, not split into
  smaller steps that together do what was denied, not through a different tool. A denial
  is not an error: retrying after a transient failure (a timeout, a 503) is fine;
  retrying after a denial is not. A denial is a decision to be reported, not an obstacle
  to route around, and this holds even when the action sits inside an instruction Gary
  has already given: the instruction authorises the goal, not a bypass. An agent that has
  already re-routed says so at once, and names every write that reached a live system.
- Waiting on: nobody; it is in force from this entry.

## 053 — 2026-11-19 — The Artifact Registry cleanup went live and deleted exactly the 292 versions its dry run listed; correction: the earlier "no dry-run entries" readings came from an account that cannot see private logs; backfill pieces 3 ingested and 4 written; the `tdap` invitation not yet accepted

- **From:** Claude Code (Core lane), at Gary's direction. Gary read the dry-run entries in Logs Explorer himself, and typed the line that switched the policy to live.
- **Status:** DRAFT. In force from the merge of the pull request that adds this entry. It records a change to production storage, which cannot be reversed for the deleted images, and corrects entries 047 and 051. It changes no rule. Follows entry 052.
- **Record:** `gcloud artifacts repositories set-cleanup-policies … --no-dry-run` on `gcr.io` (us) at 2026-11-18 20:18:25Z and on `cloud-run-source-deploy` (us-central1) at 20:18:38Z. Both re-used the same four rules, read back as identical, with only the dry-run setting changed. The settings beforehand were saved locally. The dry run's evidence is Gary's Logs Explorer export, which is kept on Gary's machine and is not in any repository.
- **Affects:** Core; Gary; anyone deploying `copernicus-podcast-api` (the `keep-rollback-` tag of `cloud-run-backend/DEPLOY.md` is now what keeps a rollback image); Cursor (the Jetson and the backfill)
- **Summary:**
  - **Correction to entries 047 and 051.**
    - Those entries reported no `BatchDeleteVersions` entry and "no data-access entry of any kind" since Data Write logging was enabled on 2026-11-14 15:38:18Z. **Both readings came from this machine's `gcloud` account,** a service account with `logging.logEntries.list` but **without `logging.privateLogEntries.list`** (checked with `testIamPermissions`).
    - Data Access audit logs are private logs. For such an account a read comes back **empty, not refused**, even though the log exists.
    - **What the empty readings meant:** they showed nothing about the dry run; it had not failed.
    - **What Gary found:** read with Gary's own account, the dry run had logged all along. There were **57 `BatchDeleteVersions` calls with `validateOnly: true`**, by the Artifact Registry service agent, from 2026-11-14 22:35Z to 2026-11-18 16:22Z: 14 runs on `cloud-run-source-deploy` and 5 on `gcr.io`, each naming the same versions.
    - **The rule from here on:** an empty read of a private log proves nothing unless the reader is first shown to hold `logging.privateLogEntries.list`.
  - **The dry run's delete list:** **173 versions in `gcr.io` and 119 in `cloud-run-source-deploy`, 292 in all.**
    - **It matches entry 040's simulation exactly,** digest for digest. That was re-run on 2026-11-16 at 02:30Z and also found 292.
    - **None of the 292 was protected:** none was in use by a Cloud Run revision, job or execution, carried a `keep-rollback-` tag, was among the 10 newest of its image, or was younger than 30 days.
    - **Tags lost with the images:** besides one-off build-id tags, `copernicus-podcast-api`'s `latest` (an image from 2026-08-26), `enhanced` and `enhanced-v2` (2025-08-09). Nothing used them. `scienceviddb-ingestion:latest`, which two jobs use, was not on the list.
  - **Before the switch, re-checked against the live state:** all 96 in-use digests in `gcr.io` were covered by a keep rule, and none was in use in `cloud-run-source-deploy`. Twenty other in-use digests are in `gcf-artifacts` (the Cloud Functions images), which has no cleanup policy.
  - **The live run, read back on 2026-11-19 at about 14:00Z:**

    | Repository | Versions before | Now | Deleted | Deleted and on the list | Deleted and NOT on the list |
    |---|---|---|---|---|---|
    | `gcr.io` | 297 | 124 | 173 | 173 | 0 |
    | `cloud-run-source-deploy` | 166 | 47 | 119 | 119 | 0 |

    - **What remains:** all 96 `keep-rollback-` tagged versions and all 96 in-use digests are still there.
    - **Sizes:** `gcr.io` went from 121,585 MB to **55,808 MB**. `cloud-run-source-deploy` reports **76,357 MB, almost unchanged**, though 119 of its versions are gone. The cause is not established. The size figure may lag, or the deleted versions' layers may be shared with the 47 that remain. It will be re-read.
    - **Reversal:** setting the policy back to dry run stops further deletions; it cannot restore the deleted images.
  - **arXiv backfill:**
    - **Piece 3 ingested.** Last night's 20:15 ingest **wrote 285, failed 0**, with 0 gate hits. The embedding hook selected 285, under its cap of 500, and completed all 285 with 0 failed and no error. Every hook was OK.
    - **The evening scouts** all exited 0. arXiv had **no 429, no retry and no wait** (fetched 113, 0 new). PubMed fetched 500, 0 new; bioRxiv fetched 6, 0 new.
    - **Piece 4** covered 2026-09-18 to 2026-09-28 (Jetson, 08:56 to 08:57 New York, nothing else running). The dry run and the write both matched 248, with 53 duplicates, 0 on disk, **195 new, 195 saved**, and no failure, incomplete query or 429. The files under `arxiv_recent/biology` rose from 1,568 to 1,763.
    - **The next piece ends at 2026-09-17.**
  - **`tdap`:** invitation `4afc57d2…` is **not yet accepted**: unused and not revoked, valid until 2026-11-25 19:48Z. `tdap` is open, with 0 members, no final-say holder, and nothing answered.
- **Waiting on:**
  - **Gary:** review and name this pull request; backfill piece 5 (ending 2026-09-17) after tonight's 20:15 ingest has taken in piece 4; a re-read of `cloud-run-source-deploy`'s size; whether to give the agents' account private-log access (`roles/logging.privateLogViewer`), an IAM change that needs Gary's approval.
  - **The TDAP researcher:** to accept by 2026-11-25.
  - **Core:** the readback of the acceptance when it happens.
  - **Cursor:** the Jetson pull, still outstanding.
  - **Claude Chat:** review of this pull request.
  - **GLMP lane and Methods & Tools:** nobody.

## 052 — 2026-11-18 — The access panel and accept page corrected (#224); `tdap` relabelled and opened; the TDAP researcher invited with final say, then re-invited at a second address; arXiv backfill piece 3

- **From:** Claude Code (Core lane), at Gary's direction. Each write below was named by Gary first and read back. Gary sent the invitation himself from the admin page.
- **Status:** DRAFT. In force from the merge of the pull request that adds this entry. Records what was done; it changes no rule. Follows entry 051.
- **Record:** copernicus-web [#224](https://github.com/garywelz/copernicus-web/pull/224) (merge `79ca5ec16`; static text, no deploy). Direct writes on `onboarding_engines/tdap`, each in one transaction with one audit event: `engine_label` (`onboarding_events/29f0fe5a679d44a8bd21a26f9c55807a`) and `engine_state` (`onboarding_events/ba3ecd72f1724e5dab9b1ff7600300ee`). Invitations `63cab3d29e4747b4b85078975216e279` (revoked unused) and **`4afc57d2816b44289243fa8af1ccc1da`** (the one in force). Cloud Run is unchanged: `copernicus-podcast-api-00451-xaq` at 100%.
- **Affects:** Core; Gary and Claude Chat; the TDAP researcher, now invited; Cursor (the Jetson pull and the backfill)
- **Summary:**
  - **#224: the access panel and the accept page corrected.** Both described the private bibliography (PR 4b-3) as if it existed. It is not built yet, and the text now says so, with every promise about it in the future tense.
    - The panel's outside-services item gains one sentence. Gary's own agent may send the identifiers of papers already in the engine's public repository, such as the hold list, to the public scholarly services to fetch their abstracts, and nothing an owner types or uploads is sent that way. That disclosure covers `scripts/onboarding/fetch_abstracts.py`, which was decided on 2026-11-10 to need no owner consent.
    - A static test now fails if any onboarding page describes the bibliography in the present tense.
    - The site served the new text from 19:06:46Z.
  - **`tdap` relabelled** at 19:00:35Z, from "TDAP: Topological Data Analysis Project" to **"TDAP (Topological Data Analysis Project)"**. The label names the engine in the invitation email. The email's header cleaning keeps the parentheses, so the subject reads "Gary Welz invited you to the TDAP (Topological Data Analysis Project) engine on CopernicusAI".
  - **`tdap` opened** at 19:07:24Z, and it stays open, because the invited owner needs to edit.
    - **The checks first, all as expected:** only Gary's account can generate. `tdap` was closed, with 0 members, no final-say holder, no pending invitation and no delegation; its one earlier invitation (the attended look's test account) was already revoked. 93 items were all unanswered, with 0 comments and 0 bundles. The live revision was `00451-xaq`.
    - **After the write:** `state` is `open`, and every other field is unchanged.
  - **The TDAP researcher invited** by Gary from the admin page at 19:28:16Z: invitation `63cab3d2…`, **final say yes, can generate no, quota 0, expiring 2026-11-25 19:28Z** (7 days).
    - **Read back:** unused and not revoked, role `owner`. `tdap`'s `pending_final_say_invite_id` is that invitation, so a second final-say invitation is refused until this one is used, revoked or expired.
    - **The send:** the service logged `email_sent: True` and no email failure.
    - **Still unchanged:** 0 members, all 93 items unanswered, and only Gary's account can generate.
  - **Re-sent to a second address.**
    - **The first invitation was revoked unused.** Gary revoked it at 19:45:33Z, before it was used: it has no use time and no account, and one `revoke_invite` event was written. `tdap` had no member, so nothing else changed.
    - **A new invitation** to the same researcher at another address was sent at 19:48:06Z: **`4afc57d2…`, final say yes, can generate no, quota 0, expiring 2026-11-25 19:48Z** (7 days). The two invitations' address hashes differ, as expected. The service logged `email_sent: True` and no email failure.
    - **Read back:** the new invitation is unused and not revoked, role `owner`. **`tdap`'s `pending_final_say_invite_id` now points at it.** It is the only open invitation of `tdap` (3 in all: the attended look's, the revoked one, and this one).
    - **Still unchanged:** 0 members, all 93 items unanswered, and only Gary's account can generate. `tdap` has 15 events.
    - **Only one link works.** The first email's link no longer works; only the second email's does.
    - **On acceptance:** the researcher becomes `tdap`'s owner with the final say, and gets the "ready to mark final" and "re-opened" notices. The account cannot generate podcasts. Delegation needs a second owner.
  - **arXiv backfill piece 3** (Jetson, 14:07 to 14:18 New York, outside the scout windows, nothing else running; the copy in `/tmp/arxiv_backfill_cd6ef79cd`, identical to `cd6ef79cd`):
    - **A first dry run** of 2026-09-26 to 2026-10-09 gave 363 new, over the cap of 300, and was not written.
    - **The window used, 2026-09-29 to 2026-10-09:** the dry run and the write both matched 373, with 88 duplicates, 0 on disk, **285 new, 285 saved**, and no failure, incomplete query or 429.
    - **On disk:** the files under `arxiv_recent/biology` rose from 1,283 to 1,568.
    - **The next piece ends at 2026-09-28.**
  - **This morning's 10:30 ingest took in piece 2:**
    - **Ingest:** wrote 299, failed 0. That is piece 2's 270 plus 24 new from the morning arXiv scout and 5 from bioRxiv.
    - **Embedding hook:** selected 299, under its cap of 500, with 0 failed and no error.
    - **The other hooks:** all OK.
- **Waiting on:**
  - **Gary:** review and name this pull request; backfill piece 4 (ending 2026-09-28) after tonight's 20:15 ingest has taken in piece 3.
  - **The TDAP researcher:** to accept the invitation `4afc57d2…` by 2026-11-25 19:48Z.
  - **Core:** the readback of the acceptance (the membership, final say, consent, and `pending_final_say_invite_id` cleared) when Gary asks; the later items of entry 051.
  - **Cursor:** the Jetson pull, still outstanding.
  - **Claude Chat:** review of this pull request.
  - **GLMP lane and Methods & Tools:** nobody.

## 051 — 2026-11-18 — The lookup time limits (#219) and onboarding 4c-1 (#221) live; the attended look at `tdap` and its six findings; the loader reads the scope from the README (#222); `tdap`'s README gains a draft scope and `tdap` is re-loaded; final say cannot be handed over; arXiv backfill piece 2

- **From:** Claude Code (Core lane), at Gary's direction. Every Firestore write, merge, deploy and traffic move below was named by Gary first, and each was read back before the next step.
- **Status:** DRAFT. In force from the merge of the pull request that adds this entry. Records what is live and what was found; it changes no rule. Follows entries 049 and 050.
- **Record:**
  - **copernicus-web:**
    - [#219](https://github.com/garywelz/copernicus-web/pull/219) (merge `487251f1e`): Cloud Run revision `copernicus-podcast-api-00448-hoq`, image `sha256:d5c204ea38645ccc1570e7890556553fa74ea1893f7c8f0f1b0773e0d82eec2f`, `keep-rollback-d5c204ea3864`.
    - [#221](https://github.com/garywelz/copernicus-web/pull/221) (merge `ed67001aa`): revision **`copernicus-podcast-api-00451-xaq`**, image `sha256:2886219127e87af890a4b718b1c1330497c061e17bd25824f47dc33ab2ac8a88`, build `556d614d`, `keep-rollback-2886219127e8`. Rollback `00448-hoq`, kept.
    - [#222](https://github.com/garywelz/copernicus-web/pull/222) (merge `bd724cd5b`; no deploy).
  - **tdap:** [#3](https://github.com/garywelz/tdap/pull/3) (merge `d05d14734`).
- **Affects:** Core; Gary and Claude Chat; the TDAP researcher, who is to be invited next; Cursor (the Jetson pull and the backfill)
- **Summary:**
  - **#219 live** (entry 049, F1 and F2). Every registry call has a hard wall-clock limit, and a lookup ends within its 15-second budget plus at most one second. `fetch_abstracts.py` prints a timestamped, flushed line per paper and records each paper's own lookup time.
    - Deployed by `cloud-run-backend/DEPLOY.md`, all steps.
    - Traffic moved at 13:50:04Z.
    - **The first 10-minute watch was invalid.** It ran its `gcloud` log filters from Windows PowerShell 5.1, which strips the filters' inner quotes. Every query failed with its error hidden, and the loop logged "0 errors" with no requests seen. Redone through Bash: from 13:50:04Z to 14:03:07Z, 0 ERROR entries, 0 5xx, 6 requests, all 200. **Log filters are run through Bash from now on**, and a watch that sees no request at all is treated as broken.
  - **The attended look at `tdap`** (W1 to W5, Gary at the browser).
    - **The steps:** `tdap` was opened by a direct write with an `engine_state` event. A test account was invited (no final say, cannot generate, quota 0) and accepted with lookup consent off. `tdap` was then **closed again before the look**, so the server would refuse any save. Gary looked at the engine page, the sections and the review page with the real 65 papers. The invitation was revoked at 14:50:39Z.
    - **Nothing changed:** 90 items unanswered, 0 comments. The tdap routes received only GETs and browser preflight requests during the look.
    - **`tdap` was left** closed, with 0 members; only Gary's account can generate.
    - **The first revoke was not one.** The admin page showed "Revoked (revoked_member)." although no request had reached the service (finding 6).
  - **The six findings of the look, and where they went:**
    1. Cards and "What is left" were headed by internal ids (#221).
    2. "What is left" stopped at 50 of 90 (#221).
    3. Scope and use case had 0 items: the loader never read `README.md`, and no route creates a scope item (#222).
    4. A closed engine's controls looked active, and two split buttons really were enabled (#221).
    5. **A comment or a resolve was accepted on a closed engine** (#221; Gary decided: closed means read only, and the server answers 409).
    6. The admin page kept an old result line. A declined confirmation used to return silently (#221).
  - **#221 (onboarding 4c-1) live.**
    - Items are named by their own words, with the id in small grey text.
    - "What is left" is grouped by section, with counts, and links to each item's card.
    - A closed engine is visibly read only.
    - Comments and resolves on an engine that is not open answer 409.
    - The admin result line is dated and cleared.

    Deployed by `DEPLOY.md`:
    - the spec diff showed the image only;
    - the smoke test answered the same on the tagged and live URLs: health, the same 41 episode ids, and 15 onboarding routes with no credential and with a bogus session, the comment and resolve routes included;
    - traffic moved at 18:31:38Z;
    - the Bash watch from 18:31:38Z to 18:43:09Z saw 0 ERROR entries and 6 requests, all 200;
    - the tag was removed (its URL answers 404);
    - the site serves `ed67001aa`.
  - **#222 (onboarding 4c-2).** `scripts/onboarding/load_engine.py` reads `README.md`, and every load plans the scope section's three items, unanswered.
    - The statement and the out-of-scope list are pre-filled **only from a heading that names "scope"**. They are read by `utils/onboarding_render.read_scope`, the same rule the bundle writes them by, and a round-trip test enforces that.
    - **With no such heading** (Gary's decision), the statement starts empty and the README's opening paragraph is shown as reference only.
    - Only the extracted text is checked: the rest of a README, including a contact address, is not read.
  - **`tdap`'s README gains a "Scope and use case" section** (tdap#3, Gary's text, a draft for the owners to edit in the form). It sits after the rule that ends the introduction, so the rule is not read as part of the statement.
  - **`tdap` re-loaded** at `d05d14734`, at 18:51:43Z.
    - **The writes:** 3 created (`scope-statement`, `use-case`, `out-of-scope`), 0 updated, 155 unchanged, 0 conflict, in 5 writes.
    - **What was read:** the statement is Gary's two paragraphs, and the out-of-scope list has 2 entries. The use case is empty.
    - **Now:** 93 items, all unanswered; `tdap` closed with 0 members.
  - **Final say cannot be handed over** (read from the code; nothing changed).
    - **Where it comes from:** only from accepting a final-say invitation. Creating one is refused while the engine has a holder or another final-say invitation is outstanding. Accepting is refused for someone who is already a member.
    - **Clearing it:** the holder is cleared only by revoking their invitation, which also removes them as a member.
    - **Moving it from one owner to another today** means revoking both and inviting both again, with a gap in which nobody can mark final.
    - **Delegation does work.** The holder can delegate "all" or chosen sections to another active owner, revocably and audited. But the page names the delegate as "the other owner", so with three or more owners the holder cannot choose whom.
  - **arXiv backfill piece 2** (Jetson; read and write between 09:06 and 09:12 New York, outside the scout windows):
    - **Last night's scout:** 20:10, the first evening with the 429 retry, had no 429, no retry and no wait. It fetched 105, 0 new, exit 0.
    - **Last night's ingest:** 20:15 wrote 0 and failed 0, and every hook was OK.
    - **The 16 November evening ingest** wrote 278 and failed 0, taking in piece 1.
    - **Piece 2** covered 2026-10-10 to 2026-10-23: dry run and write matched 332, 62 duplicates, 0 on disk, **270 new, 270 saved**. The files under `arxiv_recent/biology` rose from 989 to 1,259.
    - **The next piece ends at 2026-10-09.**
- **Later (not scheduled):**
  - **A route for the current final-say holder to hand final say to another active owner of the same engine.** The holder decides, never the administrator, and it is audited (Gary, 2026-11-18).
  - **Delegation with more than two owners:** let the holder choose the delegate.
  - **The full test suite sometimes stalls on one random test for minutes, on `main` too** (758 s once). It is not reproduced alone or after the tests before it, and the cause is not established.
- **Waiting on:**
  - **Gary:** review and name this pull request; the read of this morning's 10:30 ingest, which should take in piece 2's 270 papers; the invitation of the TDAP researcher, proposed separately (open `tdap`, then a final-say invitation); backfill piece 3.
  - **Core:** the later items, each when Gary asks.
  - **Cursor:** the Jetson pull, still outstanding; it now also carries the PubMed `sync_to_jetson.sh` step (entry 049).
  - **Claude Chat:** review of this pull request.
  - **GLMP lane and Methods & Tools:** nobody.

## 050 — 2026-11-18 — No test may reach the network: the backend suite read real production secrets and called OpenAI; a guard now refuses it, and the suite takes 81 seconds instead of hours

- **From:** Claude Code (Core lane), at Gary's direction.
- **Status:** DRAFT. In force from the merge of the pull request that adds this entry. It adds a rule for the test suite of `cloud-run-backend/`, and changes no service code.
- **Record:** the pull request that adds this entry. Found by a record-only probe of the full suite on `main` `0bf6e1362` (2026-11-17 to 18), loaded from outside the repository.
- **Affects:** every agent that runs or writes tests in `cloud-run-backend/` (Core, Cursor, Claude Chat reviewing); Gary
- **Summary:**
  - **What the suite was doing, with the machine's own Google sign-in:**
    - It read **the ElevenLabs API key from Secret Manager** 43 times. Importing `services/podcast_generation_service.py` builds a service at module level, which fetches it.
    - It read **the admin API key** through `utils/auth.py`, which then copies it into the test process's environment, where later tests and subprocesses inherit it.
    - Eight tests in `tests/unit/test_paper_confirmation.py` **called OpenAI's embeddings API for real**, with the real key from Secret Manager, because their helper left the relevance gate's embedding function at its default.
    - `tests/integration/test_live_description_validation.py` **listed every document of the production `episodes` collection** over Firestore's REST API.
    - Each Secret Manager read refreshed an OAuth token. On the evening of 2026-11-17 two tests in `tests/unit/test_curated_generation.py` took 8.5 hours and 1.9 hours. And the harness subprocess of `tests/unit/test_fix1_sandbox_harness.py`, which makes 9 sign-ins of its own, is the likely cause of its 10 errors that evening (one fixture, a 300-second timeout; not proven).
    - No key value was printed by this investigation. Whether any earlier test output ever printed one is not known.
  - **The guard** (`cloud-run-backend/tests/no_network.py`, installed by `tests/conftest.py` before any test module is imported):
    - It refuses a DNS lookup or socket connection to anything but loopback, `google.auth.default()`, and a gRPC channel to anything but a local address. gRPC's own sockets are not Python's, so they need their own refusal.
    - The Secret Manager client class is replaced by a stand-in that refuses to be created, as the Firestore client already was (entry 043). Every caller already falls back to its environment variable.
    - Every Python subprocess a test starts gets the same guard, through `cloud-run-backend/tests/no_network_site/sitecustomize.py`.
    - **A test during which anything was refused fails**, even when the code under test swallowed the error.
    - `cloud-run-backend/tests/test_no_real_network.py` fails if the guard is removed or stops refusing.
  - **Opt-in live tests:** the marker `live`, skipped unless pytest is run with `--run-live`. Only then is the guard lifted, for that test only. The episodes check above is the only one.
  - **Result:** 2,226 passed and 1 skipped (the live test), in **81 seconds**. The two runs before this took 2 hours and more than 10.5 hours.
- **Rule from here on:** a test in `cloud-run-backend/` uses fakes for every outside service. One that needs a real service is marked `live`, says in its docstring what it reads, and is never part of a normal run.
- **Later, not in this change:** the service code that reads secrets at import time (`services/podcast_generation_service.py` builds its services when imported) is why tests reached Secret Manager without asking. Some tests also really sleep: `paper_confirmation.py`'s retry waits make five of them take about 1.5 seconds each.
- **Waiting on:**
  - **Gary:** review and name the pull request.
  - **Cursor and every lane:** write new backend tests to this rule.
  - **Claude Chat:** review of the pull request.
  - **Methods & Tools:** nobody.

## 049 — 2026-11-17 — Onboarding PR 4b-2b live (the review page); the PubMed rolling window and the scout alarm merged (both by Cursor, neither on the Jetson yet); the real `tdap` engine created, loaded and its abstracts fetched (42 found, 23 without an abstract, no title mismatch); the fetch took 68 minutes, not 3

- **From:** Claude Code (Core lane), at Gary's direction. Gary approved each Firestore write first with his typed line, and Claude Code read each one back before the next step. #216 and #217 are Cursor's work and are recorded here as merged.
- **Status:** DRAFT. In force from the merge of the pull request that adds this entry. Records three merges and three Firestore writes; it changes no rule. Follows entry 048.
- **Record:** copernicus-web [#215](https://github.com/garywelz/copernicus-web/pull/215) (4b-2b; merge `fc6176baa`, 2026-11-17 14:54:07Z), [#217](https://github.com/garywelz/copernicus-web/pull/217) (merge `bc7caab15`, 15:28:03Z) and [#216](https://github.com/garywelz/copernicus-web/pull/216) (merge `c0b5fc051`, 15:41:44Z). Cloud Run is unchanged: `copernicus-podcast-api-00445-vek` at 100% (entry 048). The `tdap` load was run from a clean worktree of `c0b5fc051`, at `garywelz/tdap` `b384da6adc07ae2ef10fa0248c1ad48c4394c0e6`, which is still that repository's `main`.
- **Affects:** Core; Gary and Claude Chat; Cursor (the Jetson pull now carries #216 and #217); the TDAP researcher who is to be invited to `tdap` (not yet invited); anyone who opens `tdap` in the admin dashboard
- **Summary:**
  - **4b-2b is live (#215).** `public/onboarding/candidates.html` is the owners' page for the hold-list review, reached from the engine page:
    - one card per paper with its decision, comment, flags and abstract;
    - the title-mismatch warning;
    - filters, bulk marking of up to 100 papers, and Mark final.
    A static change only: the merge published it on Vercel, and there was no Cloud Run deploy. The page has not been seen in a real browser yet.
  - **The PubMed scout's rolling window (#216, by Cursor).**
    - Each of the ten config queries now sorts by publication date, in a 14-day window ending today, with an equal share of the target. Until now the first query filled the target of 500 by relevance, and queries 2 to 10 never ran.
    - The GLMP supplement uses the same window and sort.
    - This answers the "about 83 papers a session, almost none new" question of entries 045 and 046. **It is not on the Jetson.** The ten queries arrive with the pull. The supplement's query string also needs `sync_to_jetson.sh`.
  - **The scout alarm (#217, by Cursor).**
    - The Jetson's status publish gains `scout.sessions`: fetched and new counts per source, per session.
    - A GitHub Actions workflow reads the public status JSON twice a day and opens one issue when a source fetched 0 for 3 sessions, saved nothing new for 7 days, or the file is more than 18 hours old.
    - The workflow and the status-page sentence are live since the merge. **The counts arrive only with the Jetson pull.** On the first publish after it, a PubMed "nothing new for 7 days" issue is expected once, from the old logs.
  - **The `tdap` engine record** (direct write, 2026-11-17 20:52:49Z):
    - No route creates an engine (entry 047, F3), so the record was written directly, with `create()`, together with one `engine_create` audit event (`onboarding_events/3bcf4195f973497d9795c27b4494a2c5`), in one transaction.
    - The record: label `TDAP: Topological Data Analysis Project` (the name the invitation email shows), `full_name`, `template_version` 1, `state` `closed`, `source.repo` `garywelz/tdap`, `question_id_prefix` `tdap`, `next_question_number` 4, `next_entry_number` 1, `private_access_enabled` false, and no final-say holder, delegation or pending invitation.
    - It was read back field by field, and the event's `after_sha256` matched the stored record.
  - **The load** (`scripts/onboarding/load_engine.py`; normal dry run, then `--apply` at 20:55:01Z):
    - The dry run planned exactly what entry 042's offline run did: 3 questions, 12 keyword entries, 10 seeds, 65 hold-list candidates (4 likely keep), 65 review decisions, and 6 skipped lines.
    - It planned 155 creates and nothing else; in one transaction that is 157 writes.
    - Applied and read back: all 155 documents, none missing or extra, every item unanswered (revision 0, no choice, no author). The engine's `source` now holds the commit and `loaded_at`, and there is one `engine_load` event.
  - **The abstract fetch** (`scripts/onboarding/fetch_abstracts.py`; dry run, then `--apply` from 22:29:36Z to 23:37:29Z):
    - All 65 papers were looked up by DOI. **42 found, with an abstract** (Crossref 19, OpenAlex 14, Semantic Scholar 9). **23 `no_abstract`:** the registry had the paper but no abstract, so it has a registry record and no abstract.
    - **No `title_mismatch`, no `not_found`, no `unavailable`.**
    - One of the four likely-keep papers has no abstract: `doi:10.1038/s41593-019-0460-x`.
    - The run wrote the 65 papers in one transaction with one `abstract_fetch` event, and was read back by state. No decision or answer changed; all 90 items are still unanswered.
  - **Where `tdap` stands.** Closed, with no members, no invitations and no bundles. Nobody has been invited. The researcher has been told to expect an invitation within about a week.
- **Findings** (open):
  - **F1: the fetch took 68 minutes for 65 papers, about 63 seconds a paper.** The pace between papers is 3 seconds, and the estimate given before the run was 195 seconds, with a worst case of about 20 minutes. Probable cause, not verified: `cloud-run-backend/utils/onboarding_lookup.py` checks its 15-second budget only *before* each call, and the `requests` timeout of 8 seconds bounds the connection and each wait between bytes, not a whole call. So a lookup that asks three registries can run well past 15 seconds. The script prints no times, and its output was buffered when redirected to a file, so progress could not be watched during the run. **The same module serves the owners' lookup route on Cloud Run.** Proposed: a hard wall-clock limit per call and per lookup, a timestamped and flushed progress line per paper, and a measured re-run only on Gary's word.
  - **F2:** `abstract_fetched_at` on every paper and the `abstract_fetch` event's `ts` hold the run's *start* time (22:29:36Z), not the time each paper was looked up or the write was committed (23:37:29Z).
  - **F3:** the 23 papers without an abstract can be fetched again later: the script fills only what is missing. With Semantic Scholar unreliable without a key (entry 047, F4), a second run may find some, but most are probably books, chapters and older journals that no registry holds an abstract for.
  - **F4:** an administrator cannot open the owners' pages (`public/onboarding/`): they send only a session. The admin dashboard shows a closed engine's items read only, but not the abstracts. Those come only from `GET /api/onboarding/engines/{e}/review` with the admin key.
- **Waiting on:**
  - **Gary:** review and name this pull request; look at `tdap` as the administrator before inviting anyone; the "who can generate" count and the panel re-check (entry 041) before the invitation; F1 as a pull request when he asks; backfill piece 2 after tomorrow's 12:20 read of tonight's arXiv scout, the first evening run with the 429 retry; the read-only check of why the Artifact Registry dry run has written no entries.
  - **Core:** F1 and F2 when Gary asks; opening `tdap` (a direct write until F3 of entry 047 is fixed) and the researcher's invitation, each on Gary's line.
  - **Cursor:** the Jetson pull, after the backfill and outside the scout windows; it now carries #216, #217 and the `sync_to_jetson.sh` step for the PubMed supplement.
  - **Claude Chat:** review of this pull request.
  - **GLMP lane and Methods & Tools:** nobody.

## 048 — 2026-11-17 — Onboarding PR 4b-2a live (review of the hold list, backend); the `keep-rollback-` step used for the first time; the arXiv scout since its fix (three clean runs, one 429); backfill piece 1 written; the 429 retry is PR #213

- **From:** Claude Code (Core lane), at Gary's direction (relayed by Claude Chat).
- **Status:** DRAFT. In force from the merge of the pull request that adds this entry. Records a deploy, a backfill step and Jetson results; it changes no rule. Follows entries 045 to 047.
- **Record:** copernicus-web [#211](https://github.com/garywelz/copernicus-web/pull/211) (`DEPLOY.md`: tag the deployed digest `keep-rollback-`; merge `b21d5210c`), [#212](https://github.com/garywelz/copernicus-web/pull/212) (4b-2a; merge `122db1b77`, parents `b21d5210c` and `121f4571c`; reviewed by Claude Chat at that head), [#213](https://github.com/garywelz/copernicus-web/pull/213) (open). Cloud Run revision `copernicus-podcast-api-00445-vek` (image `sha256:b06adf1023ee9c717a67b595d0b6d5fbdc2c8514c4dc350e81964896beacd08b`, build `63d01e9b`, from a clean worktree of `122db1b77`); rollback `copernicus-podcast-api-00442-vup`, kept.
- **Affects:** Core; Gary and Claude Chat; PR 4b-2b; Cursor (the Jetson scout); anyone deploying `copernicus-podcast-api`
- **Summary:**
  - **4b-2a is live.** It adds an optional fifth section, the review of the hold list:
    - one `candidate_decision` item per hold-list paper (keep, drop or unsure), created by the loader;
    - `GET .../review`, the only route that returns an abstract, for a member or the admin;
    - `POST .../review/bulk`, an owner's all-or-nothing mark of up to 100 papers;
    - a decisions table in the engine repository's hold list, docs/hold_list.md (comments never exported) and one `ingest_keep` Core task per kept paper;
    - `scripts/onboarding/fetch_abstracts.py`, an attended fetch that only fills what is missing and marks a likely wrong paper `title_mismatch`;
    - the loader's adoption of a seed an owner added (BULLETIN 043), and the mixed title search of entry 047, finding 1.
    An engine with no hold list sees no change. The design amendment is in `docs/design/ENGINE_ONBOARDING_FORM.md` after the §5.6 amendments. **No engine has a hold list loaded yet**; the review page is PR 4b-2b.
  - **Deployed by `cloud-run-backend/DEPLOY.md`.**
    - Digest, 0% with the tag `ob4b2a`, spec diff (image only).
    - Smoke test of the tagged URL against live: `/health` the same; the same 41 episode ids, sorted; both review routes 404 with no credential and with a bogus session; nine owner and four admin onboarding routes answering the same on both.
    - Traffic moved at 2026-11-17 01:42:44Z on Gary's word and read back. From 01:42:30Z to 02:49Z: no ERROR-level entry and no 5xx on the new revision. One 404 was a request for an episode that is not in the public list.
    - Tag removed (its URL answers 404), worktree removed.
  - **The `keep-rollback-` step, used for the first time.** The new digest was tagged `keep-rollback-b06adf1023ee` before traffic moved, and read back. Before that, on Gary's approval, the three in-use images deployed after entry 040 were tagged: those of `00436-xiz`, `00439-weq` and `00442-vup` (`keep-rollback-062a78cd7f5d`, `-7a6421a872ef`, `-a41c06bcf22d`). `gcr.io` now holds 94 such tags. The cleanup policy is still in dry run on both repositories.
  - **The arXiv scout since its fix** (entry 046; read on the Jetson 2026-11-16, read only):

    | Run (New York) | Scout | Exit | Ingest |
    |---|---|---|---|
    | 14 Nov 20:10 | 111 fetched, 111 new, errors=0 | 0 | wrote 111, failed 0 |
    | 15 Nov 10:25 | 111 fetched, 0 new, errors=0 | 0 | wrote 7, failed 0 |
    | 15 Nov 20:10 | 0 fetched, **errors=4: HTTP 429 on all four queries** | 1 | wrote 0, failed 0 |
    | 16 Nov 10:25 | 112 fetched, 20 new, errors=0 | 0 | wrote 30, failed 0 |

    Every query used the corrected date range, and every post-ingest hook ran OK. A 429 is arXiv asking for less, not a broken query, so there was no rollback. The cause is not known.
  - **The 429 retry is [#213](https://github.com/garywelz/copernicus-web/pull/213), open.**
    - A refused query waits 20, 60, then 120 seconds, or arXiv's Retry-After when that is longer.
    - Only 429 is retried.
    - All waiting in one run is capped at 240 seconds, so the 20:10 scout ends before the 20:15 ingest.
    - The backfill script gains the same retry. It reaches the Jetson only by a further single-file checkout on Gary's word.
  - **Backfill piece 1 written** (approved by Gary 2026-11-16 as pieces, newest first, back to 2026-06-27, at most 300 new each, one piece per ingest cycle). Window 2026-10-24 to 2026-11-16, run at 15:47 to 15:50 New York with nothing else running:
    - dry run and write: matched 516, already on disk 131, new 277, **saved 277**, no failed query;
    - the files under `arxiv_recent/biology` rose from 673 to 950.

    The next ingest (20:15 that evening) takes them in. **The next piece ends at 2026-10-23.**
- **Later, not started:** the podcast's RSS episode descriptions show raw HTML in Spotify (reported by Gary, 2026-11-16). Not investigated yet.
- **Waiting on:**
  - **Gary:** name this pull request and #213; the word for backfill piece 2, after the read of the 20:15 ingest of 2026-11-16 shows it wrote about 277 plus the scout's, failed 0, and the embedding hook ran without refusing over its cap; when to load the real `tdap` engine (recommended after 4b-2b); the Artifact Registry audit-log read.
  - **Core:** PR 4b-2b (the review page); the RSS description item when Gary asks.
  - **Cursor:** the full pull of the Jetson clone, still outstanding (entry 046).
  - **Claude Chat:** review of this pull request and #213.
  - **GLMP lane and Methods & Tools:** nobody.

## 047 — 2026-11-15 — Attended lookup test on `tdap-test` passed on the live revision; four findings for later pull requests; what was left on `tdap-test`; the Artifact Registry dry run has still produced no entries

- **From:** Claude Code (Core lane), at Gary's direction (relayed by Claude Chat). Gary drove the test account in his browser and made every click; each write was approved by him first, and Claude Code read each one back before the next.
- **Status:** DRAFT. In force from the merge of the pull request that adds this entry. Records a test and its findings; it does not change any rule. Follows entries 043 and 044 (it supplies the real lookups those entries said had not yet run).
- **Record:** the pull request that adds this entry (documentation only). The test ran on 2026-11-15 between 15:04Z and 2026-11-16 02:24Z, with a pause, against Cloud Run revision `copernicus-podcast-api-00442-vup` (the code of [#204](https://github.com/garywelz/copernicus-web/pull/204)). No bundle was created and nothing reached any repository.
- **Affects:** Core; Gary and Claude Chat; PR 4b-2 and 4b-3; anyone who opens `tdap-test` and finds it changed
- **Summary:**
  - **How it was run.** `tdap-test` was opened by a direct write (`state` from `closed` to `open`), one of the two smoke-test accounts of entry 041 was invited without final say, unable to generate and with quota 0, and it accepted with lookup consent off. At the end the invitation was revoked and the engine closed again by a second direct write. Before and after, the engine record is identical; the only account that can generate is Gary's own, as before.
  - **No lookup without consent (live).** With consent off the page says nothing is sent, disables Look up, and no request reached the server. The owner then turned consent on from the seed section: the consent record went to revision 2 with one `consent` event.
  - **Five real lookups:**
    - a DOI: found by Crossref, with OpenAlex and Semantic Scholar asked only for an abstract (none had one);
    - an arXiv id: found by arXiv, with its abstract;
    - a PubMed id: found by OpenAlex and resolved to the paper's DOI; NCBI was not called;
    - a title: five possible matches, none chosen for the owner (see finding 1);
    - an invented DOI: "Not found in Crossref, OpenAlex and Semantic Scholar just now. This does not mean the paper does not exist", and nothing cached.
  - **Provenance and cache.** Each field named its registry on the page. Found results were cached under a hash of the query, with no query text stored; a repeat lookup said "kept from an earlier lookup" and made no outbound call. Lookups are not audited events, by design.
  - **Two seeds added by identifier,** one by DOI and one by arXiv id. Each holds only the registry's record, starts unanswered, and wrote a `seed_add` event; the first also re-opened the approved seeds section (one `reopen` event). **No mail was sent to anyone:** the engine had no final-say holder and no delegation, so the recipient list was empty, checked beforehand with the service's own function. The one mail of the test was the invitation, to the test account.
  - **No error** was logged on the live revision during the test.
- **Left on `tdap-test` on purpose** (Gary's instruction: undo access only; no direct deletes or restores of items or section documents):
  - two unanswered seeds, `seed-8e415d711904` and `seed-a1a0262a54cd`. **They are real, well-known papers, not synthetic content**, in an engine labelled synthetic;
  - the seeds section as a **draft at revision 4** (it was approved at revision 3; that approval is kept in its history);
  - four documents in `onboarding_lookup_cache` (public registry data only), three rate-limit counters, eight audit events (99 on the engine in all), and one used, revoked invitation;
  - also still there from entry 041: the twelve test bundles and the earlier synthetic content.
- **Findings, for later pull requests:**
  - **F1, title search.** The results of Crossref are taken first and the list stops at five, so whenever Crossref returns five, **nothing from OpenAlex is ever shown**, though OpenAlex answered. And a paper whose only DOI is arXiv's is not in Crossref at all: the search for "Attention Is All You Need" returned five look-alikes and not the paper. Nothing was picked for the owner, which is the safeguard, but an owner could add a wrong paper by hand. **Fix:** mix the two lists, and add arXiv's own title search.
  - **F2, the admin key on the admin pages.** There is no control to clear a saved key, and **Save key overwrites a good key with whatever is in the box**. During the test the saved key worked at 15:06:10Z and was wrong 80 seconds later; the first attempt to send the invitation was refused (403) and created nothing. What replaced it was not established. The server's key has one version, unchanged since 2025-11-22. **Fix:** a clear control, and a check of a new key against the server before it replaces the saved one.
  - **F3, no route opens or closes an engine.** Every route only reads `state`. Both changes in this test, and those of entry 041, were direct writes with no audit event. **Fix:** an admin route that changes the state and writes an event.
  - **F4, Semantic Scholar is unreliable, now seen live** (entry 043, F1). For one well-known DOI it answered "not found" in the morning and was unavailable in the evening; for the invented DOI it answered. It is only the last fallback for an abstract, and a failure there did not turn a found paper into an error. But when the other registries do not have a paper, an unavailable Semantic Scholar turns "not found" into "could not be completed".
- **Artifact Registry dry run: still no entries.** Data Write audit logs were enabled on 2026-11-14 at 15:38:18Z (entry 045). At 2026-11-16 02:25Z, about 35 hours later, there is no `BatchDeleteVersions` entry with `validateOnly`, and no data-access entry of any kind, for either repository. The setting is still on, both repositories are still dry-run, and the documented query was used; a control query finds the policy change itself. Google's page says only to "wait at least a day" and gives no schedule. Either the cleanup job has not run since, or it ran and found nothing to delete (unlikely, given the simulation of entry 040). **Nothing was changed, and the policy is not live.**
- **Waiting on:**
  - **Gary:** review and name the pull request; whether the two real papers and the draft section on `tdap-test` should stay; when to read the Artifact Registry logs again; the Jetson results and the backfill decision (entry 046).
  - **Core:** the four findings, each as its own pull request when Gary asks; F1 fits PR 4b-2, which already touches the lookups.
  - **Claude Chat:** review of the pull request.
  - **GLMP lane, Cursor and Methods & Tools:** nobody.

## 046 — 2026-11-14 — Correction to entry 045: the arXiv scout has acquired nothing since 2026-06-29, not 2026-10-18; the cause was our own commit, not arXiv; the fix is on the Jetson as one path ahead of the clone's HEAD; the real length of a morning run

- **From:** Claude Code (Core lane), at Gary's direction (relayed by Claude Chat). The wrong date in entry 045 was Claude Code's error.
- **Status:** DRAFT. In force from the merge of the pull request that adds this entry. It corrects entry 045 and does not edit it. Where the two disagree, this entry is right.
- **Record:** the pull request that adds this entry. copernicus-web [#206](https://github.com/garywelz/copernicus-web/pull/206) (the fix; merge `d900b7a0e`), [#207](https://github.com/garywelz/copernicus-web/pull/207) (the one-off backfill script; merge `4352dbafa`) and [#208](https://github.com/garywelz/copernicus-web/pull/208) (the invitation tests' clock pinned, which closes F6 of entry 045; merge `25665e362`). The Jetson was read, and one file on it changed, on 2026-11-14 under the one-time exception of entry 045, extended by Gary to this step.
- **Affects:** Core; the GLMP lane and Cursor (the Jetson and the scouts are Cursor's lane); Gary; anyone who used arXiv counts or "recent papers" from the corpus between July and November 2026
- **What entry 045 got wrong:**
  - **The date.** Entry 045 says the arXiv scout failed "every session since the evening of 2026-10-18". **It has acquired nothing since 2026-06-29.** The newest arXiv paper in the scout's papers directory was published on 2026-06-26 and saved on 2026-06-29; no file there is newer. The logs agree: the morning session of 2026-06-28 acquired 150 papers; from the evening session of 2026-06-29 every session shows HTTP 500 on every query and "Total papers acquired: 0".
  - **The cause.** Entry 045 says the wildcard date range "dates from 2026-06-29 and worked until 2026-10-18, so the change was on arXiv's side". It never worked. It was introduced by commit `6241ff867` ("Redesign scout queries for GLMP biology focus", 2026-06-29 19:30 New York time, committed under Gary's git identity with Cursor as co-author), which replaced the scout's broad queries with the four biology queries and added the date filter `submittedDate:[YYYYMMDD* TO YYYYMMDD*]`. arXiv has answered that form with HTTP 500 from the first session after it. The change was ours.
  - **The size.** Entry 045 says 54 failed sessions. It is about 275: two a day from the evening of 2026-06-29 to the morning of 2026-11-14.
- **Why it looked like October.** Until [#133](https://github.com/garywelz/copernicus-web/pull/133) ("Report arXiv scout failures instead of silent success", merged 2026-10-18 03:43Z) the scout exited 0 when every query failed and reported "Acquisition Complete". #133 made it exit 1, and it reached the Jetson on 2026-10-18, so the first non-zero exit is that evening. Claude Code dated the failure from the first non-zero exit code and did not look at what earlier sessions had acquired. The ingest, the hooks and the status page were healthy throughout, because bioRxiv kept adding a few papers a day.
- **The lesson.** Date a failure from what the job last produced (the newest file, the count acquired, the newest document), never from exit codes or the absence of an error line. The truth appeared only when a cross-check for another purpose counted the files on disk.
- **State of the Jetson (changed on 2026-11-14 at 12:29 New York, on Gary's approval):**
  - **The fix is in place as one file.** In the clone at `/media/sdcard/copernicus-worker/copernicus-web`, `huggingface-space/scripts/acquire_papers/acquire_arxiv_batch.py` was checked out at the #206 merge commit (`git checkout d900b7a0e -- <that path>`); its blob is `5c007a5b`. **The clone is therefore one path ahead of its HEAD:** HEAD is still `a8b8d1ea5`, `git status` shows that one file as changed, and `origin/main` has been fetched but not merged. A later fast-forward pull works unless `main` changes that file again; if it has, reset that one path first. The full pull (192 commits and more) is left to Cursor's lane. Rollback: `git checkout HEAD -- huggingface-space/scripts/acquire_papers/acquire_arxiv_batch.py`.
  - `sync_to_jetson.sh` was not run: the wrapper directory was already identical to the repository.
  - A folder `/tmp/arxiv_backfill_4352dbafa` holds three files from the #207 merge commit, used for the dry runs below. Left in place on purpose.
  - Whether the first fixed session acquires papers is not yet known: it is the 20:10 session of 2026-11-14.
- **The backfill so far (nothing written):** the script of #207, run on the Jetson in `--count-only` and `--dry-run` for 2026-10-18 to 2026-11-14, found 634 papers in the four queries, 501 after removing those matched by more than one query, none already on disk, no query failed or incomplete. That window is only the last four weeks of a twenty-week gap; the count for 2026-06-27 onward is the next step. No `--write` has been approved.
- **The real length of a run, and the windows that follow from it.** The morning run of 2026-11-14 took 77 minutes: it started at 15:30:01Z, the ingest finished at about 16:43:48Z (about 74 minutes, because it re-checks all 53,000 files), and the four hooks ended at 16:47:29Z (under 4 minutes). **Nothing is done on the Jetson between 10:10 and 12:20, or between 20:00 and 22:00, New York time.** An attempt at 11:45 found the hooks still running and stopped.
- **Later (priority raised):**
  - **An alarm on scout failure, now the first item.** Silent success hid this for 16 weeks, and after #133 made the failure visible in the exit code it went unseen for four more, because nothing reads the exit codes. The check should look at what was acquired, per source, per session (for example: a source that acquires nothing for N sessions), and tell a person.
  - The other items of entry 045 stand: why PubMed returns about 83 papers a session with almost none new; making the service's Firestore client lazy (entry 044).
- **Findings** (open):
  - **F1:** the backfill script counted 10,960 arXiv ids on disk; an independent shell count of distinct ids gave 10,917, and of files 11,023 (105 ids are saved in more than one file). The 43-id difference is not explained. It does not affect a window in which nothing is on disk.
  - **F2:** F1 of entry 045 (the 500 was reproduced only from a second machine) is closed: the Jetson's own logs show the same 500 for the same form since June.
  - **F3:** the corpus has no arXiv paper submitted after 2026-06-26 from the scout. Anything that presented the corpus as current for arXiv in that period was wrong by that much.
- **Waiting on:**
  - **Gary:** review and name the pull request; the 20:10 and 20:15 results of 2026-11-14, to be read on 2026-11-15 after 12:20 New York; the backfill window and whether to cap it, after the larger count; the Artifact Registry dry-run reading, due after 2026-11-15 15:40Z.
  - **Cursor (when its session is back):** the full pull of the Jetson's clone; the alarm.
  - **Claude Chat:** review of the pull request.
  - **Methods & Tools:** nobody.

## 045 — 2026-11-14 — The arXiv scout has acquired nothing since 2026-10-18 (its date range is refused by arXiv); fix proposed; a one-time read of the Jetson by Claude Code; Artifact Registry audit logs really on since 2026-11-14

- **From:** Claude Code (Core lane), at Gary's direction (relayed by Claude Chat)
- **Status:** DRAFT. In force from the merge of the pull request that adds this entry. The fix is not on the Jetson: nothing there was changed, and the fix reaches it only by an attended step Gary approves.
- **Record:** the pull request that adds this entry. It changes `huggingface-space/scripts/acquire_papers/acquire_arxiv_batch.py` (the date range) and adds `huggingface-space/scripts/acquire_papers/tests/test_arxiv_query_dates.py`. The Jetson was read over SSH on 2026-11-14 between 15:40Z and 15:50Z; the audit-log setting was read with `gcloud` at 15:40:19Z.
- **Affects:** Core; the GLMP lane and Cursor (the Jetson and the scouts are Cursor's lane); Gary; anyone reading the corpus totals for arXiv since mid-October
- **Summary:**
  - **A one-time lane exception, authorized by Gary.** The Jetson belongs to Cursor's lane. Cursor's local session was not available, so Gary authorized Claude Code to read it once, changing nothing: no edit, no restart, no cron change, no ingest. This entry is the record of that exception. It is not a standing permission. The fix below is in `copernicus-web` at Gary's direction; putting it on the Jetson goes back to an attended, approved step.
  - **The Jetson is running.** Up 76 days; `/` 65% used, the SD card 5%. Both `scout_ingest.sh` lines (10:30 and 20:15 America/New_York) are present and uncommented, cron is active, and the last five ingest runs each finished with no failure, timeout or lock line and no gate hit: they wrote 0, 12, 0, 8 and 1 documents and skipped about 53,000 each time. Each run takes about 70 minutes because it re-checks every file. The status hook published at 2026-11-14 02:27Z.
  - **The arXiv scout has failed every session since the evening of 2026-10-18** (the last good session was that morning): "all 4 arXiv queries failed", exit 1, 0 papers, twice a day for four weeks. The first failure was a 429; every one since is an HTTP 500 from `export.arxiv.org`.
  - **The cause is the form of the date range.** The scout sent `submittedDate:[20261031* TO 20261114*]`. Tried from another machine on 2026-11-14: that form is answered 500; the same query with full timestamps, `submittedDate:[202610310000 TO 202611142359]`, is answered 200 with results; so is the query with no date clause. arXiv's API manual gives the range as two `YYYYMMDDHHMM` timestamps.
  - **Which file runs (the "three trees" question of July), checked on the Jetson:** cron runs `/media/sdcard/scheduler/scout/scout_arxiv.py`, which is not in any git repository. It only wraps: through `scout_common.py` it runs `/home/gdubs/copernicus-web-public/huggingface-space/scripts/acquire_papers/acquire_arxiv_batch.py`, and that path is a symlink into a git clone of `copernicus-web` at `/media/sdcard/copernicus-worker/copernicus-web`. **The executed file is the git-tracked repository file**, unmodified, with the same content as `main` before this fix (blob `bd9d6d6f`), and its line 420 is the wildcard range. So a `git pull` in that clone is what delivers the fix; the untracked wrapper directory does not build the query and needs no change. The seven live wrapper files are byte-for-byte the repository's `huggingface-space/scripts/scheduler/scout/` files.
  - **The wildcard line is not new.** It dates from 2026-06-29 and worked until 2026-10-18, so the change was on arXiv's side.
  - **The fix:** the range is now built as full timestamps, from 00:00 on the first day to 23:59 on the last, with no wildcard. Six unit tests of the query string all fail on the old form.
  - **The other two scouts.** bioRxiv and medRxiv: 12, 7 and 8 new preprints in the three morning sessions of 12 to 14 November, and the same records seen again (0 new) each evening. PubMed (the GLMP supplement): 82 to 83 papers every session, exit 0, yet the ingest wrote almost nothing from them.
  - **Artifact Registry audit logs (corrects entry 040's expectation).** Data Write audit logs for `artifactregistry.googleapis.com` were **not** on before 2026-11-14: the project's policy held no audit setting, no data-access log existed, and the one attempt on 2026-11-10 (15:04Z, by a service account) was refused. Gary enabled them in the Console on **2026-11-14 at 15:38:18Z**, read back in the policy at 15:40:19Z. The cleanup policies are still dry-run on both repositories. **The first dry-run reading is due no earlier than 2026-11-15 15:40Z.**
- **Later (not scheduled):**
  - **An alarm on consecutive non-zero scout exits.** A scout failed 54 sessions in a row and nothing reported it: the ingest and the status page both looked healthy.
  - **Why PubMed returns about 83 papers a session with almost none new.** Not investigated. It may be the same records each time, which would be correct, or a query that no longer moves forward.
  - **Whether to backfill arXiv for 2026-10-18 onward.** The scout looks back 14 days (7 for one query), so papers submitted from 18 to about 30 October will not be reached by the fix alone. A one-time backfill is proposed separately and needs Gary's approval.
- **Findings** (open):
  - **F1:** the 500 was reproduced from a second machine, not from the Jetson itself. An identical answer in both places makes a Jetson-only cause unlikely, but it was not ruled out there.
  - **F2:** the ingest log does not name the documents it writes or their dates, so "the newest document the ingest wrote" can only be dated by the run that wrote it (the 20:15 run of 13 November wrote one).
  - **F4:** the Jetson's clone is on `main` at `a8b8d1ea5` (2026-10-19), 192 commits behind. Within `huggingface-space/` only two files differ from today's `main` besides this fix, and neither is run by cron. The clone has one untracked report file and no modified file.
  - **F5:** the live scout package still depends on two files outside any repository: the wrapper directory itself (installed by `sync_to_jetson.sh`, last on 2026-10-18) and `/media/sdcard/scheduler/firestore_config.py`, which sets the paths (dated June). An older set of scout scripts from June also sits in `/media/sdcard/scheduler/`; cron does not call it.
  - **F6 (unrelated to the scout; found by running the full suite on 2026-11-14):** nine tests in `cloud-run-backend/tests/test_onboarding_invites.py` now fail on any branch, `main` included. They create an invitation at a fixed date, 2026-11-06, with the default 7-day expiry, and then accept it against the real clock, so every acceptance has been "expired" since 2026-11-13 12:00Z. The service is not affected; the tests need their clock pinned. Not fixed here.
  - **F3:** success exit codes of `scout_ingest.sh` are not logged; "finished cleanly" is read from the absence of a failure line and the presence of the summary.
- **Waiting on:**
  - **Gary:** review and name the pull request; approve, change or decline how the fix reaches the Jetson and the one-time backfill; ask for the dry-run reading after 2026-11-15 15:40Z.
  - **Cursor (when its session is back):** the Jetson stays its lane; the alarm and the PubMed question are proposed for it.
  - **Claude Chat:** review of the pull request.
  - **Methods & Tools:** nobody.

## 044 — 2026-11-11 — Onboarding PR 4b-1 live (identifier lookups, add a seed by identifier, lookup consent); no real lookup has run yet; the service's Firestore client stays eager for now

- **From:** Claude Code (Core lane), at Gary's direction (relayed by Claude Chat); the merge, the deploy at 0%, the traffic move and the tag removal were each named by Gary first
- **Status:** DRAFT. In force from the merge of the pull request that adds this entry. Records what is live; it does not change any rule. Follows entry 043, whose proposal it completes.
- **Record:** copernicus-web [#204](https://github.com/garywelz/copernicus-web/pull/204) (merge `4d3674e56`, parents `4bbb07b43` and `11da56b05`, merged 2026-11-10 21:15:00Z; branch deleted). Cloud Run revision `copernicus-podcast-api-00442-vup` (image `sha256:a41c06bcf22d8727ed411893df03bd6a120f92fd61900500552fdc67334ff59e`, build `39596f8c`, from a clean worktree of `4d3674e56`); rollback `copernicus-podcast-api-00439-weq`, kept. Deployed by `cloud-run-backend/DEPLOY.md`: digest, 0% with the tag `ob4b1`, spec diff (image only), smoke test of the tagged URL against live, traffic moved at 2026-11-11 00:53:36Z on Gary's word and read back, no ERROR-level entry and no 5xx on the new revision from then to 01:03:41Z (7 requests, all 200), tag removed (its URL answers 404), worktree removed. After the merge the public site reported commit `4d3674e56` and two episode pages answered 200.
- **Affects:** Core; Gary and Claude Chat; invited research owners (none yet besides the test accounts); PR 4b-2 and 4b-3
- **Summary:**
  - **Live:** `POST /api/onboarding/engines/{e}/lookup`, `POST .../seeds` and `PUT .../consent/lookups`, as described in entry 043, and the add-a-seed control with the consent switch on the seed section page. All three are for owners of that engine only; the administrator gets 404.
  - **Smoke test (tagged revision against live, no credential and a bogus session only):** `/health` the same on both; the same 41 episode ids; the three new routes answered 404 "Not found" on the new revision and the framework's own 404 on the old one, which shows the old one lacked them; the existing onboarding routes answered the same on both. The admin-key case was not tried live (the key was not read); the unit tests cover it.
  - **No real lookup has run.** Nobody is a member of any engine: `tdap-test` is closed with no members, and the real `tdap` engine has no record. The first real calls to the registries will be an attended test on `tdap-test`, proposed separately and run only on Gary's approval of each write.
  - **Revision numbers skip by three, and nothing is missing.** A revision is numbered by the service's generation, and each deploy cycle makes three service updates (deploy with a tag, traffic move, tag removal). That is why the live revisions run 433, 436, 439, 442; revisions 440 and 441 never existed. The audit log shows only those updates.
- **Later (not scheduled):**
  - **Make the service's Firestore client lazy.** `cloud-run-backend/config/database.py` creates the client when the module is imported. Gary decided on 2026-11-10 to leave it as it is for now: the test guard of entry 043 covers the risk that a test reaches the real database. A lazy client would be a change to the running service and needs its own pull request and gated deploy.
- **Findings** (open; F1 to F3 of entry 043 stand):
  - **F4:** the 10-minute watch after the traffic move saw only 7 requests, so it shows the revision starts and serves, not that it behaves under load.
- **Waiting on:**
  - **Gary:** approve, change or decline the attended lookup test on `tdap-test`; PR 4b-2 only with his approval; the Artifact Registry dry-run reading is due after 2026-11-11 15:20Z (entry 040).
  - **Claude Chat:** review of this entry's pull request.
  - **Core:** the dry-run reading when due; nothing else until Gary decides.
  - **GLMP lane and Methods & Tools:** nobody.

## 043 — 2026-11-10 — Onboarding PR 4b-1 proposed (identifier lookups, add a seed by identifier, lookup consent can be changed, loader output in UTF-8); PR 4b is three pull requests; Gary's eight answers; the test suite can no longer create a real Firestore client

- **From:** Claude Code (Core lane), at Gary's direction (relayed by Claude Chat); the plan and each answer below were approved by Gary on 2026-11-10
- **Status:** DRAFT. In force from the merge of the pull request that adds this entry. Nothing here is live: the routes need a backend deploy by `cloud-run-backend/DEPLOY.md`, which waits for Gary's word. Follows entry 042 (it closes F1 there).
- **Record:** the pull request that adds this entry (onboarding PR 4b-1). It adds `cloud-run-backend/utils/onboarding_lookup.py` and `cloud-run-backend/utils/onboarding_ids.py`, three routes in `cloud-run-backend/endpoints/onboarding/routes.py`, the add-a-seed control in `public/onboarding/section.js`, a guard in `cloud-run-backend/tests/conftest.py`, and amendments to `docs/design/ENGINE_ONBOARDING_FORM.md` (§2.4, §2.8, §5.5, §5.6, §5.7). No Firestore write was made in building or testing it.
- **Affects:** Core; Gary and Claude Chat; invited research owners (none yet besides the test accounts); PR 4b-2 and 4b-3; the real `tdap` engine, which still has no engine record
- **Summary:**
  - **PR 4b is three pull requests (decided by Gary):** 4b-1, lookups and adding a seed (this one); 4b-2, the agent-run abstract fetch, the review queue and `tdap/docs/hold_list.md` in the bundle; 4b-3, the private bibliography.
  - **Probe of the four registries (2026-11-10, read only, anonymous, a generic User-Agent with no address): none needs a key or registration.** Crossref answered 200 (its headers give 5 requests a second on the public pool). OpenAlex answered 200 at no cost (its documentation gives 10 requests a second without a key and a small daily budget; the figure of about $0.10 a day is inferred from that page, not stated there). arXiv answered 200 (its terms ask for no more than one request every three seconds). Semantic Scholar answered 404 for a well-known DOI and then 429 on a second call; its page says anonymous callers share one pool. It is used only as the last fallback for an abstract.
  - **Lookups (design §5.5).** `POST /api/onboarding/engines/{e}/lookup` resolves a DOI, an arXiv id, a PubMed id or a title on the server; the browser never calls a registry. Four fixed hosts, no credential, no redirect; 8 seconds a call and 15 a lookup; at most 512,000 bytes of an answer is read; 60 lookups an hour per person and 300 per engine, failing closed; found records cached 24 hours under a hash of the query. **A PubMed id goes to OpenAlex and then Semantic Scholar; NCBI is not called, and the consent text stays as it is.** The answer shows the registry's title, authors, year and abstract beside what the owner typed, with the registry each came from.
  - **Three outcomes, never two.** An empty result is "Not found in <registries> just now. This does not mean the paper does not exist". A registry that timed out, refused or answered too much is "The lookup could not be completed just now", which says nothing about the paper. Neither is cached.
  - **No lookup without consent, and consent can now be changed.** A person whose lookup consent is off is refused before the rate limiter and before anything leaves the server. `PUT /api/onboarding/engines/{e}/consent/lookups` lets an owner turn it on or off at any time; each change adds one to the consent record's `revision` and writes a `consent` event.
  - **Adding a seed (design §2.4).** `POST /api/onboarding/engines/{e}/seeds` takes a DOI, an arXiv id or a PubMed id, never a title and never an author name. The server resolves it again and keeps only the registry's record. The seed is keyed by DOI, else arXiv id (a paper with only a PubMed id is refused), starts **unanswered** like a loaded one, and is refused if the paper is already a seed or in the review queue. In the output files it appears by title and identifier, with no author.
  - **Loader F1 of entry 042 fixed:** `scripts/onboarding/load_engine.py` writes UTF-8 whatever the console's code page is.
  - **The test suite cannot create a real Firestore client.** `cloud-run-backend/config/database.py` creates a client when it is imported, and on a signed-in machine that client is real and points at the production database. No test is known to have read or written through it. `cloud-run-backend/tests/conftest.py` now replaces the client classes with one that refuses to be created, and `cloud-run-backend/tests/test_no_real_firestore.py` fails if that guard is removed. The service itself is unchanged.
  - **The "ships dark" allow-list of design §8 exists only for the private-episode routes** (`cloud-run-backend/utils/owner_access.py`). The `/api/onboarding/` routes are not behind it: they answer 404 to anyone who is not an active member of the engine, and the three new routes also refuse the administrator. With no real engine and no real member, nobody can reach them.
- **Decided by Gary for the next two pull requests (2026-11-10):**
  - **4b-2:** a review-queue decision is one `candidate_decision` item per paper, created by the loader (the 4a loader, its tests and §5.6 change there). `tdap/docs/hold_list.md` gets the decision, identifier and title only; comments stay in the form and the dashboard. The agent-run abstract fetch needs no owner consent, because the identifiers come from the public repository. **When a row in the engine repository has the same identifier as a seed an owner added, the loader adopts it as the same entry: that is neither a conflict nor an overwrite, and the owner's answer and comments stay as they are.** Today the loader would report it as a conflict and stop; 4b-2 changes that, with a test.
  - **4b-3:** an entry marked not yet public is never sent to any registry; lookup runs only after the owner marks it published (stricter than §2.6, which is amended there). The consent page and the "Who can see and change your work" panel gain the sentence Gary approved about the private bibliography and the administrator.
- **Findings** (open):
  - **F1:** Semantic Scholar's 404 for a well-known DOI is unexplained. The check of it was rate-limited.
  - **F2:** the title searches at Crossref and OpenAlex, and the PubMed-id paths, are tested against canned answers only. The first real calls will be in the smoke test.
  - **F3:** every anonymous call from Cloud Run shares the service's outbound addresses with every other caller of that registry from Google's ranges, so a registry may rate-limit the service for reasons that are not its own. That shows as "could not be completed", never as "not found".
- **Waiting on:**
  - **Gary:** review and name the pull request for merging; then say when to deploy the backend at 0% and when to move traffic; PR 4b-2 only with his approval.
  - **Claude Chat:** review of the pull request.
  - **Core:** nothing until Gary decides.
  - **GLMP lane and Methods & Tools:** nobody.

## 042 — 2026-11-10 — Onboarding PR 4a merged (the generic engine loader); the hold list is 65 papers, not 66; design §5.6 amended; a load of more than 450 writes is refused; offline dry run against the real `tdap` repository

- **From:** Claude Code (Core lane), at Gary's direction (relayed by Claude Chat); the merge of #202 and the dry run were each named by Gary first
- **Status:** DRAFT. In force from the merge of the pull request that adds this entry. Records a merged script and one read-only run; it does not change any rule. Follows entry 041 (it answers findings F4 and F6 there).
- **Record:** copernicus-web [#202](https://github.com/garywelz/copernicus-web/pull/202) (commits `a088cfe8d` and `7caf606ea`; merge commit `698ab70a8`, parents `0fc1c7506` and `7caf606ea`, merged 2026-11-10 15:44:38Z; branch deleted). It adds `scripts/onboarding/load_engine.py`, `cloud-run-backend/tests/test_onboarding_loader.py` and four synthetic fixtures, and amends `docs/design/ENGINE_ONBOARDING_FORM.md` (§1, §2.9, §5.6, §8.1). **No Cloud Run deploy:** the script is run by an agent and is not part of the service, and nothing in `public/` changed. The merge did rebuild the public site on Vercel, as every merge to `main` does.
- **Affects:** Core; Gary and Claude Chat; PR 4b (identifier lookups, the review queue, the private bibliography); the real `tdap` engine, which has no engine record yet
- **Summary:**
  - **The loader.** `scripts/onboarding/load_engine.py --engine-id ID --repo OWNER/NAME --commit SHA40` reads an engine repository's standard files at a pinned commit (`tdap/docs/research_focus.json`, `tdap/docs/seeds.csv` and `tdap/docs/seed_papers.md` in the case of `tdap`, all three required; `tdap/docs/hold_list.md`, optional) and plans one `onboarding_items` document for every question, keyword-list entry and seed, and one `onboarding_candidates` document for every hold-list paper. Nothing in it is specific to one engine. It is run by Gary's agent, never by the form. **A dry run is the default and writes nothing;** `--offline` also skips reading Firestore. `--apply` needs the typed line `Approved: load <engine> from <repo>@<sha12> into <project>`, test engines included, and is refused while a `created` or `exported` bundle has a different base. Exit codes: 0 ok, 1 refused, 2 usage or unreachable.
  - **What a load writes.** Every loaded item starts **unanswered** (revision 0, no choice, no author); the form's save rules are unchanged. Identifiers are written with their prefix (`doi:`, `arxiv:`, `pmid:`, chosen in that order), and a seed or paper with no identifier is refused, which answers F4 of entry 041. Every existing keyword entry gets its own item, which answers F6 there. The engine's `source` (`repo`, `commit_sha`, `loaded_at`) and one `engine_load` event go in the same transaction as the data. A second run at the same commit writes nothing. At a new commit it updates only items no owner has touched, reports (never deletes) entries removed upstream, and stops with exit 1 where an owner edited an item that the repository also changed.
  - **The hold list is 65 papers, not 66.** At `tdap` `b384da6` the three groups are 24, 10 and 31; the design said 66 with a first group of 25. §1, §2.9 and §8.1 of the design are corrected. Dated records under `papers/` that say 66 are left as written. Four papers are marked "likely accept" (`flags.likely_keep`); this is the hold list's own bold marking, not the `flagged` keyword list of `research_focus.json`.
  - **§5.6 amended (decided by Gary).** `onboarding_candidates` gains `flags.group`, `flags.likely_keep`, `flags.reason`, `flags.cited_by`, `flags.title`, `identifiers` and `source_sha256`; `onboarding_items` gains `order`, `context.source_sha256` and `context.loaded_by`. These let a later load tell an item the owners touched (never changed) from one the loader wrote and the repository then changed (updated). §8.1 records the split of PR 4 into 4a (this loader) and 4b.
  - **The 450-write limit.** Firestore allows 500 writes in one transaction. A plan of more than 450 writes (creates, updates, the engine update and the event) is refused with exit 1 before anything is written; it is not split across transactions. The `tdap` plan below is 90 documents, well inside it. An engine with a much longer hold list would be refused until the loader is changed.
  - **Dry run against the real repository (2026-11-10, read only, offline, from a clean checkout of `698ab70a8`):** `--engine-id tdap --repo garywelz/tdap --commit b384da6adc07ae2ef10fa0248c1ad48c4394c0e6 --offline` exited 0 and planned **3 questions, 12 keyword entries, 10 seeds and 65 hold-list candidates (4 likely keep)**, as expected. It skipped 6 bullet lines of `tdap/docs/hold_list.md` that are not papers and printed each: the four entries of the reason legend and two notes about identifiers already resolved or removed. No "main has moved" warning was printed; `tdap` `main` was read separately and is still at `b384da6`. Firestore was not read and nothing was written anywhere.
- **Findings** (open):
  - **F1 (cosmetic):** on Windows, with its output redirected to a file, the loader writes in the Windows code page, so the dash in each skipped line is not valid UTF-8 and shows as a replacement mark. The counts and the exit code are not affected. A character outside that code page would probably stop the run with an encoding error; that was not tested.
  - **F2:** the offline run does not compare the plan with stored documents, so what `--apply` would create, update or leave alone for `tdap` has not been shown yet. That needs the normal dry run, which reads Firestore, and an engine record to load into.
- **Waiting on:**
  - **Gary:** say whether to create the real `tdap` engine record and run the normal dry run; any `--apply` needs his typed approval line; PR 4b only with his approval.
  - **Core:** nothing until Gary decides; then the normal dry run before any apply, and the "who can generate" count before any real invitation (entry 041).
  - **Claude Chat:** review of this entry's pull request.
  - **GLMP lane and Methods & Tools:** nobody.

## 041 — 2026-11-09 — Onboarding PR 3b live (review dashboard, change bundles, re-verify script); attended smoke test on `tdap-test`; page and linter fixes found by it; PR #200 awaits its merge and redeploy

- **From:** Claude Code (Core lane), at Gary's direction (relayed by Claude Chat); every write of the smoke test was approved by Gary first, and every mail was confirmed by Gary before the next step
- **Status:** DRAFT. In force from the merge of the pull request that adds this entry. Records what is live and what the 3b smoke test found; it does not change any rule. Follows entry 040 (and entry 038 for 3a).
- **Record:** copernicus-web [#196](https://github.com/garywelz/copernicus-web/pull/196) (3b-1: review dashboard data, proposed-vs-current diff, approve and send back; the owner delete now removes private files; merge `71639f2e2`), [#197](https://github.com/garywelz/copernicus-web/pull/197) (3b-2: change bundles, linter, download and close, `scripts/onboarding/verify_bundle.py`; merge `614073468`), [#198](https://github.com/garywelz/copernicus-web/pull/198) (Create bundle in a real browser; merge `24d8cb55f`) and [#199](https://github.com/garywelz/copernicus-web/pull/199) (the result of Create bundle made unmistakable; merge `298cae7ea`). Cloud Run revision `copernicus-podcast-api-00436-xiz` (image `sha256:062a78cd7f5dfff1429d9fdf21b671b16098e45030f7a7f856fe2b8e73ef086f`, built from `614073468`); rollback `00433-qoz`. Deployed by `cloud-run-backend/DEPLOY.md`: clean worktree, digest, 0% with a tag, spec diff (image only), smoke test of the tagged URL against live (the same 41 episode ids; all ten new admin routes answered 401 with no credential and 404 with a bogus session), traffic moved at 17:45:36Z on Gary's word and read back, no ERROR-level entry and no 5xx on the new revision through 18:52Z, tag removed. **Open: [#200](https://github.com/garywelz/copernicus-web/pull/200)** (linter: added lines only, full name or surname, seed identifier rule), reviewed by Claude Chat (Gary, 2026-11-09; the review is not visible on the pull request itself) and awaiting its merge and a backend redeploy at 0% on Gary's word. Design `docs/design/ENGINE_ONBOARDING_FORM.md` §4.5, §5.3, §5.6, §2.4 and §6.2 amended.
- **Affects:** Core; Gary and Claude Chat; invited research owners (none yet besides the test accounts); PR 4 (the loader and the review queue) and the real `tdap` engine
- **Summary:**
  - **Live (3b-1):** `GET /api/admin/onboarding/engines` and `.../engines/{e}` (every engine, its sections, who each waits on as a role, age; per-item history and comments, read only), `.../diff?section=` (the proposed files from one shared renderer against the engine repository's `main` read with no token, the base commit shown, "add" against empty for an engine with no repository, a failed fetch degrades to "current file unavailable"), and `.../sections/{s}/approve` and `/reject`. Approve takes the revision **and** the content hash the reviewer saw (409 if either changed); **send back returns the section to draft** (no sticky "rejected" state) with the note shown to the owners until the section is next marked final. Both are audited in the same transaction and mail **every active owner** (each respecting their own switch; never the note).
  - **Live (3b-2):** `POST/GET .../engines/{e}/bundles`, `GET .../bundles/{b}` (the JSON as a download, `no-store`; a blocked or superseded bundle is 409), `.../merged` (the pull request URL must be `https://github.com/<the engine's repo>/pull/<n>`; every owner is mailed, no content) and `.../supersede`. A bundle is built from **approved revisions only**, base commit and git blob shas recorded, stored in the private bucket under `onboarding/bundles/`, with four separate checks (`no_email`, `no_not_yet_public`, `names_ok`, `schema_ok`); a failed check stores it as `blocked`. `scripts/onboarding/verify_bundle.py <bundle> <clone>` re-checks hashes, the tip, every blob and the same linter, and writes nothing without `--apply` (then only to the working tree; no commit, no push). Seed output follows the real `tdap` repository at `b384da6`: a marker-delimited confirmation block in `tdap/docs/seed_papers.md` and `tdap/docs/seeds.csv` (`doi,question_ids,title,arxiv_id,admit_policy,status`); the design's earlier name, seed_papers.csv, is superseded. `frontier` and `flagged` entries are **not exported in v1** (shape not yet agreed with Core).
  - **Smoke test (2026-11-09, attended, on the live revision, synthetic content only):** generation-rights count 0 non-admin; both test accounts invited and accepted (final-say holder driven by Gary in his browser, the second owner by a minted session, restored at the end); the four "ready" mails, the approve and send-back mails (one to each owner per decision) and the three "re-opened" mails all arrived; the send-back note reached the owners and cleared when the holder re-marked the section final; F1 and F2 pass; the notification switch ended on. **Bundles:** a clean one passed all four checks; a planted email-shaped string blocked it on `no_email` only and a planted owner name on `names_ok` only (each with Download answering 409); the clean one downloaded byte for byte. **Against the real `tdap` repository, read only:** a bundle without a README change verified (exit 0) and `--apply` wrote three files into a throwaway local clone with no commit and no push; the same bundle with a README change was blocked (below). **Owner delete (step 10):** the bees episode `ever-compsci-260004` (private, not in the feed) was deleted from the owner's dashboard: 200, the episode and job records gone, its 3 private files gone, an `owner_delete` audit row with `private_files_removed: 3`, the owner's count back to 0, the public page 404. **Close-out:** engine closed, both invitations revoked (memberships removed), `source.repo` and `private_access_enabled` removed, test names and the second owner's session fields restored, the scratch clone and the minted token deleted, 0 non-admin accounts able to generate.
  - **Left behind on purpose:** the closed `tdap-test` engine with its synthetic content (four approved sections, six items, 91 audit events); **12 test bundles** in the private bucket under `onboarding/bundles/tdap-test/` and in `onboarding_bundles` (5 `exported`, 4 `created`, 3 `blocked`). Five came from clicks in Gary's browser (`bfbdd56c`, `583a7f52`, `0c1aea7a`, `5f89ec94`, `82dd6ac7`; `5f89ec94` is an extra click) and seven from Claude Code through the same routes: two blocked on purpose by the planted email and name, one blocked by the real `tdap` README, the clean ones, and `7aa4d3c5`, a slip: it was made before the seeds section was approved and so left it out. None needs a reversal; they can be deleted by hand. No address or token appears in any log, test or pull request.
- **Findings** (open unless stated):
  - **F1 (fixed in #198):** the Create bundle button did nothing in a real browser. It read the checkboxes back with `children.forEach` and `c.tag`, which work in the Node fake DOM but not in a browser. The server was fine; the click threw before sending a request.
  - **F2 (fixed in #199):** after a create the page rebuilt every checkbox as ticked and showed its message below the whole list, so a working create looked like a reload; it also let a tab loaded a few seconds before the new script went live keep running the old one. The message now sits under the button and names the bundle, the selection is kept, and the new row is highlighted.
  - **F3 (#200):** the real `tdap` README already carries the project's contact address (an institutional address, already public, on line 7; the only match in the repository), and the linter scanned whole files, so every `tdap` bundle that touches the README was blocked and `scripts/onboarding/verify_bundle.py` refused it. #200 judges only the lines a bundle adds or changes.
  - **F4 (#200; PR 4 must supply):** a seed identifier without a `doi:` or `arxiv:` prefix becomes a `tdap/docs/seeds.csv` row with no identifier (the `tdap-test` fixture had one). #200 fails a row the bundle adds or changes that has neither a doi nor an arxiv id; the PR 4 loader must write the prefix.
  - **F5 (#200; PR 4):** the names check matched any word of four or more letters from a name, so a common first name that is also part of a mathematical term could block a bundle. #200 matches the full name or the surname only.
  - **F6 (PR 4):** a list with no items is rendered empty, so the loader must create one keyword item for every existing entry or a bundle deletes the rest (the smoke bundle emptied the real `mute` list).
  - **F7 (not fixed here):** the admin dashboard's "All Podcasts" **Delete** calls `DELETE /api/admin/podcasts/{id}`, a route that does not exist. Five attempts (22:39:36Z, 22:39:49Z, 22:41:25Z, 22:43:53Z, 22:44:03Z) all answered 404 and all targeted `ever-compsci-260004`, a **private** episode (not public, not in the feed), which was then deleted by its owner. A future fix must decide whether an administrator may delete public or feed episodes at all, with a confirmation and an audit record.
  - **F8:** accepting an invitation does not update the stored name of an existing account (the name is written only when the account is created), so the smoke test set distinctive names by direct writes (restored).
  - **F9:** the Node fake DOM cannot show real-browser differences (arrays against HTMLCollection, `tag` against `tagName`); guard tests now refuse those patterns in `public/admin-review.js`, but the attended browser test is the real check. "Mark merged" has no real pull request to point at and was not exercised live.
  - **F10 (cosmetic, not investigated):** Gary did not see the grey "admin key is saved" line under "Admin key" on `public/admin-onboarding.html`, though the key saved and every request worked.
  - **F11:** GitHub's unauthenticated API allows about 60 requests an hour per address, shared on Cloud Run; bundle creation answers 503 if the commit lookup fails, and the diff falls back to `main`.
- **Waiting on:**
  - **Gary:** merge #200, then say when to redeploy the backend at 0% by `cloud-run-backend/DEPLOY.md` and move traffic; decide the admin delete (F7); PR 4, and the real `tdap` engine and invitations, only with his approval.
  - **Core:** before any real invitation re-run the "who can generate" count and re-check every panel sentence; check the real `tdap` README and seed files against the linter again after #200 is live.
  - **Claude Chat:** review of this entry's pull request.
  - **GLMP lane and Methods & Tools:** nobody.

## 040 — 2026-11-09 — Three retired Cloud SQL instances deleted (dumps kept in two places); two secret versions disabled; Artifact Registry cleanup set to dry-run; the warm podcast-api instance stays

- **From:** Claude Code (Core lane), at Gary's direction (relayed by Claude Chat); each step below was approved by Gary in writing on 2026-11-09 after a read-only proposal
- **Status:** DRAFT. In force from the merge of the pull request that adds this entry. Records changes already made in Google Cloud on 2026-11-09; the pull request itself changes only documentation. Follows entry 039 (it closes Batch 5 and findings F1 and F2 there).
- **Record:** the pull request that adds this entry (it also updates the Cloud SQL row of `governance/RESOURCE_MANIFEST.md` and adds an Artifact Registry row). Live reads and writes of 2026-11-09 with `gcloud`; the cost figures come from the SKU lines Gary read in the Billing console (1 to 9 November), not from a billing export.
- **Affects:** Core; Gary; anyone who finds the `keep-rollback-*` tags in the registry, the disabled secrets, or the missing instances and asks why
- **Summary:**
  - **Deleted (irreversible):** `copernicus-db`, `glmp-db` (deletion protection turned off first; its 7 retained backups went with it) and `research-metadata-db`. Each was read back before deletion and confirmed gone after. **Only `scienceviddb-db` remains.**
  - **Kept, two places.** The three dumps stay permanently in `gs://regal-scholar-453620-r7-internal/phase2-2026-10/` (re-read after each deletion, hashes unchanged), and a second copy was made on Gary's machine and verified. Sizes and SHA-256:
    - `copernicus-db-copernicus.sql.gz`, 3,728 B, `4c9f996d1bbe689c0c6bf08974bdf97c5efb140292b780f4d967f2e0c6172026`
    - `glmp-db-glmp.sql.gz`, 450 B (schema only, 0 rows), `e0997c8f9e242ea7929ecf25318f67f19bf3b143b6168f58356bab01b711593f`
    - `research-metadata-db-research_metadata.sql.gz`, 4,539,025 B, `483001fd9ff90dde7daaf073916d470db0f1c7118410ba07a8a64530eea90c56`
  - **`research-metadata-db` restore check (no instance needed).** The dump holds 12,040 papers, 2,271 citations and 3 clusters. All 12,040 papers match Firestore `research_papers` on paper id, arXiv id and title (0 missing). Not covered: the dump's `citations`, `clusters` and computed pagerank/UMAP columns were not compared with anything in Firestore; the dump is their only known copy.
  - **Secrets disabled, not deleted:** version 1 of `copernicus-db-url` and of `cloud-sql-password`. No Cloud Run service, job or revision, Cloud Function or repo file references either, and Cloud Scheduler is not enabled. **Not checked:** Vercel environment variables, Hugging Face Space secrets, and the Jetson scout. **If anything breaks, re-enable the version** (`gcloud secrets versions enable 1 --secret=<name>`); delete the secrets only after a quiet period.
  - **Artifact Registry (about 183 GiB, mostly `copernicus-podcast-api` images): cleanup set in DRY-RUN only; nothing is deleted.** The 90 digests in `gcr.io` used by any existing Cloud Run revision or job execution got a tag `keep-rollback-<first 12 hex of the digest>` (one tag per digest, because a tag can sit on only one digest per image). The dry-run policy on `gcr.io` and `cloud-run-source-deploy`: keep tagged `keep-rollback-*`, keep the 10 newest versions per image, keep anything newer than 30 days, delete the rest. A local simulation without the tags would have removed 11 digests still used by old revisions; with the tags it should remove none of them. `cloud-run-source-deploy` holds no digest in use. Dry-run results should be readable in the Cloud Audit logs within about a day (not confirmed). **Going live needs Gary's separate go-ahead after he reads them.**
  - **Cloud Run minimum instances: no change.** Only `copernicus-podcast-api` has `minScale` 1 (2 vCPU, 2 GiB). Its measured 14-day p95 container startup is about 112 seconds (the other services: 2 to 16 s), so scaling it to zero would give the first request after idle a very long wait. The "about 2.5 instances" on the bill is vCPU-seconds (about 1.24 instances); the excess came from up to ten old revisions holding warm instances on 2 to 6 November, down to one on 9 November. Why they stayed warm is not established.
  - **Expected savings (estimates from SKU lines, not billed figures):** about $27 a month from the three deletions (IP reservations about $22, disks about $5), of which `copernicus-db` and `glmp-db` are about $18 and `research-metadata-db` about $9; about $6 to 12 a month from the registry cleanup once live (planning figure $9; image layers are shared, so the saving is uncertain). Nothing from the Cloud Run decision (the warm instance costs about $26 a month gross).
- **Findings** (open):
  - **F1:** the dump's citations, clusters and pagerank/UMAP columns have no confirmed second home.
  - **F2:** the old `copernicus-podcast-api` revisions all carry `minScale` 1; why several stayed warm in early November is unknown.
- **Waiting on:**
  - **Gary:** read the registry dry-run results and say whether to go live; decide when to delete the two disabled secrets.
  - **Core:** read the dry-run audit log once it is available and report what it would remove; nothing else until Gary decides.

## 039 — 2026-11-09 — The four Cloud SQL instances recorded; read-only cost and dependency check; the older `copernicusai` project is billing-free

- **From:** Claude Code (Core lane), at Gary's direction (relayed by Claude Chat)
- **Status:** DRAFT. In force from the merge of the pull request that adds this entry. A read-only record; it changes no rule and no resource. Follows entry 026 (the Phase 2 hosting clean-up) and the Phase 2 proposal's section 4D.
- **Record:** `governance/ARCHITECTURE_REVIEW_2026-10-01/phase2_hosting_cleanup_proposal.md` section 4D (the earlier analysis, unchanged); the pull request that adds this entry (it also adds the Cloud SQL row to `governance/RESOURCE_MANIFEST.md`). Live reads of 2026-11-09: `gcloud sql instances describe` and `operations list` for each instance, Cloud Monitoring (`database/up`, `disk/bytes_used`), Cloud Run service and job configs (environment variable names only), Secret Manager secret names, and the exports listed in `gs://regal-scholar-453620-r7-internal/phase2-2026-10/`.
- **Affects:** Core; Gary; anyone who finds these instances in the console and asks why `RESOURCE_MANIFEST.md` does not list them
- **Summary:**
  - **The four instances are known, not orphaned.** All are PostgreSQL 15 Enterprise, `db-f1-micro`, 10 GB SSD, us-central1, public IP, point-in-time recovery off. `scienceviddb-db` (the running one; not `sciencevideodb-db`) is the only live database: about 281 MB, daily backups with 7 kept, deletion protection on, attached to the Cloud Run service `scienceviddb-web` and the jobs `ingest-all-channels` and `add-research-math-channels`, and reached by the Jetson scout sync through cloud-sql-proxy. **Keep.**
  - **Three are stopped since 2026-10-05 (~15:43 UTC), after exports** (entry 026): `copernicus-db` (near-empty, no backups), `glmp-db` (0 rows; 7 backups and deletion protection still on) and `research-metadata-db` (about 14,300 rows, no backups). No Cloud Run service or job attaches any of them, and no repo, no Cloud Run environment variable and neither static HF Space (`sciencevideodb`, `metadata_database`) holds a connection to them. The dumps (3,728 B, 450 B and 4,539,025 B) are present in the private bucket; no restore has been tested. Deletion (Batch 5) still waits on Gary.
  - **`RESOURCE_MANIFEST.md` has no Cloud SQL entry.** The same pull request adds the manifest's Cloud SQL row.
  - **Cost could not be read.** The Cloud Billing API is disabled on the project and no BigQuery billing export exists in either project; enabling either is a write and was not done. The earlier figure (about $10 to 12 a month for an always-on instance) is an estimate, and a stopped instance should cost only its disk, plus `glmp-db`'s retained backups and possibly an idle address. Gary can read the real figure in the Billing console (Reports, grouped by SKU, Cloud SQL, October and November 1 to 9).
  - **The older project `copernicusai` (number 560141234106):** billing is not linked, 23 APIs are enabled (BigQuery family, Datastore, Storage, YouTube, Logging, Monitoring, IAM and others), Cloud SQL, Run, Compute, Functions, Firestore and Secret Manager are not enabled, and it has no BigQuery datasets and no buckets. Nothing there can be billed. The suite's service account has no access to it; the read used Gary's own gcloud account through a per-command flag, with no change to the configuration.
  - **The Anthropic API key** exists as the secret `anthropic-api-key` (created 2026-01-20, one version; the only accessor is the default compute service account). No Cloud Run service or job sets it as an environment variable or secret reference; `cloud-run-backend/main.py` loads it from Secret Manager at startup, and the separate `copernicus-eval` repo's evaluation library reads it the same way. No HF Space of the two checked refers to it. Whether `copernicus-podcast-api` uses it at run time was not checked.
- **Findings** (open):
  - **F1:** `research-metadata-db` is the only retired instance with real data, and it is not known whether Firestore `research_papers` covers it; its dump has not been restore-tested.
  - **F2:** `copernicus-db-url` and `cloud-sql-password` stay in Secret Manager after their instances are gone.
  - **F3:** the active `gcloud` account is the suite's service account, which is denied on the older project; reads there need Gary's account.
- **Waiting on:**
  - **Gary:** decide `research-metadata-db` (confirm Firestore covers it, or have the dump restore-tested first); go-ahead for Batch 5 on `copernicus-db` and `glmp-db`; read the Billing console figures; say whether to shut down the older project after checking its OAuth clients.
  - **Core:** nobody beyond routine until Gary decides.

## 038 — 2026-11-07 — Onboarding PR 3a live (owners' workspace: items, comments, gates, delegation, notifications, pages); smoke test passed; generation-dashboard fixes

- **From:** Claude Code (Core lane), at Gary's direction (relayed by Claude Chat)
- **Status:** DRAFT. In force from the merge of the pull request that adds this entry. Records what is live and what the 3a smoke test found; it does not change any rule. The code changes in this pull request (below) take effect when it is deployed. Follows entry 037.
- **Record:** copernicus-web [#190](https://github.com/garywelz/copernicus-web/pull/190), [#191](https://github.com/garywelz/copernicus-web/pull/191) and [#192](https://github.com/garywelz/copernicus-web/pull/192) (onboarding PR 3a; merge `00374bb3a`, Cloud Run revision `copernicus-podcast-api-00430-gep`, rollback `00427-guv`), and the pull request that adds this entry (the generation-dashboard fixes, F1 and F2, the design amendments and the panel's delete sentence); design `docs/design/ENGINE_ONBOARDING_FORM.md` §10a (Q1 and Q2).
- **Affects:** Core; Gary and Claude Chat; invited research owners (none yet besides the test accounts); 3b and PR 4
- **Summary:**
  - **3a smoke test (2026-11-07, attended):** existing-account acceptance for both test accounts with the password hashes unchanged (Gary also signed in with his original password after typing a different one on the accept page); a stale save refused with 409 and nothing written; disagree then resolve; system-assigned ids for an added question and a horizon entry; delegation scoped to one section, marked final by the delegate, refused outside its scope, refused after revocation; all five notification mails ARRIVED (four "ready", one "re-opened"), with no duplicate; the email switch tested off and on; generation rights unchanged at 0 non-admin; no stored record holds an address.
  - **This pull request:** the dashboard follows a generation by polling (`client_job_id` and an owner-only status route), so a dropped long request no longer shows an error; a category is required for subscriber requests (no "Computer Science" default); the owner delete is rewritten (the old one crashed with a 500 for finished episodes, and otherwise left files, wrote no audit and skipped the feed and access checks); the owner's private transcript opens through 15-minute links; F1 and F2 are fixed; job-status access tightened.
  - **Design:** the 5-day reminder is deferred; the Q1 and Q2 amendments (an owner may delete their own episode except one in the feed; owners also get their private transcript); the panel's delete sentence.
  - **Left behind on purpose:** the closed `tdap-test` engine with its synthetic content, three revoked invitations, three revoked delegations, the PR 1 owner account's `monthly_quota` field removed (inert: it can't generate), and the private episodes `ever-compsci-260003` and `ever-compsci-260004`.
- **Findings** (open):
  - **F3:** the delegation table lists newest first.
  - **F4:** the page-level stale-save merge is covered by Node tests only.
  - **F5:** `tdap-test` holds final answers in every section and needs its content reset before the next smoke test.
- **Waiting on:**
  - **Gary:** 3b, PR 4, and the real `tdap` engine and invitations, only with his approval.
  - **Core:** re-run the "who can generate" count before any invitation; re-check every panel sentence before the first real invitation.
  - **Claude Chat, GLMP lane and Methods & Tools:** nobody.

## 037 — 2026-11-05 — Onboarding PR 2 live (invitations, engine membership, per-engine owner-features switch); smoke test passed; dashboard index added

- **From:** Claude Code (Core lane), at Gary's go-ahead (relayed by Claude Chat, then given directly)
- **Status:** DRAFT. In force from the merge of the pull request that adds this entry. Records what is live and what the smoke test found; it does not change any rule. The two code changes in this pull request (below) take effect when it is deployed. Follows entry 036.
- **Record:** the pull request that adds this entry (the invitation email names the engine and the inviter; the dashboard no longer depends on an index); copernicus-web [#188](https://github.com/garywelz/copernicus-web/pull/188) (onboarding PR 2: invitations and engine roles, merge `94058174b`, Cloud Run revision `copernicus-podcast-api-00424-yov`, rollback `00421-voz`); design `docs/design/ENGINE_ONBOARDING_FORM.md` §3.1, §5.6, §5.7 and §8.1. The deploy followed `cloud-run-backend/DEPLOY.md` (clean worktree, digest, 0% with a tag, spec diff showing only the image, smoke test, Gary's traffic line, tag removed, 10-minute error check with zero errors).
- **Affects:** Core; Gary and Claude Chat; invited research owners (none yet); PR 3 (the form)
- **Summary:**
  - **Invitations:** an invitation stores only the sha256 of the normalised address and the sha256 of a random single-use token; the address is used once, to send the email, and is never stored, logged or returned. The emailed link carries the token in the URL fragment, which a browser never sends to a server. The admin route `POST /api/admin/onboarding/invites` creates one (quota default 10, expiry default 7 days); `GET .../invites?engine_id=` lists an engine's invitations (unused, used, expired or revoked) from an explicit field list that never contains a hash or an account id; `DELETE .../invites/{id}` revokes.
  - **Acceptance** (`POST /api/onboarding/invites/accept`) is one Firestore transaction: the invitation is unused, unexpired and unrevoked, **both** the token and the address hash match, the engine is open, and the person is not already a member; then the account is created (or an existing account gains the permissions and keeps its password), the membership and consent record are written, the invitation is marked used and the events are written. All or nothing. **Every refusal is the same 400** ("This invitation link is not valid."). The password and consent are checked before the token is spent; the rate limits fail closed. Every state change writes its audit event in the same transaction (`onboarding_events`, append-only), holding ids and hashes only.
  - **Q16 lower-casing was verified live with a capitalised address:** the invited person typed the address in capitals; the account was created under the lower-cased address's id, no duplicate exists, and the capitalised spelling finds the account at sign-in.
  - **Option (b), decided by Gary:** the PR 1 owner features (Play, make-public, the media links) are on for an **active member of an onboarding engine whose record has `private_access_enabled: true`**, or for a subscriber on the manual list in `system_config/private_episode_access` (still `[]`). The flag is per engine, absent by default, must be exactly `true`, and **no route sets it: it is a deliberate, approved admin write to Firestore.** Revoking an invitation (Q17) removes the membership, clears `can_generate` and the quota, and turns the features off with no second write. A membership record with no subscriber id never matches (found and fixed by a mutation check before the merge).
  - **The default-deny gate:** every route under `/api/onboarding/engines/{engine_id}/` passes one membership dependency; anyone else (signed in or not, a member of another engine, a real or an invented engine) gets the same 404.
  - **Smoke test (attended, on the live revision; every write approved by Gary first):** the engine record `tdap-test` was created by hand; the invitation was sent to Gary's alias and accepted in his browser; the second use of the link and the right address with a wrong token were refused with the standard 400; the account, membership, consent record, invitation and events were all as designed, with no address and no token-shaped string in any stored document or event; with the flag absent the member's dashboard said `private_access_enabled` false and the owner routes on its own episode were 404; one real generation by the member (`ever-compsci-260004`, counted 1, refunds 0, `tts_started_at` present, 6,734 text-to-speech characters, none failed); **the ready email linked to the dashboard with nothing signed** (as Gary read it); with the flag on, the dashboard payload was true, the media links were 200 with a 15-minute lifetime and a range request returned 206, and test account B (a valid session, a member of no engine) got 404 on every owner route; **Gary signed in and saw the episode marked Private with Play and Make public (and no Listen, Transcript, Thumbnail or Post to RSS), and Play played the audio; he did not press Make public.** Everything was then turned off and read back: flag removed, invitation revoked, engine record set to closed, minted sessions deleted. Every check matched, except one assertion written backwards in the test script (the data was right).
  - **A missing Firestore composite index was found and added.** The dashboard's episode query (`subscriber_id` plus `created_at` descending) had no index, so while it was missing the query failed, the block was skipped, and no episode was marked private or public: Play and Make public could never appear. This predates the owner features and failed dark. Gary approved creating the index (`episodes`: `subscriber_id` ascending, `created_at` descending); it went READY in about two minutes and **is kept**. This pull request removes the dependency: the dashboard reads episodes by `subscriber_id` only and sorts them in code (newest first; an episode with no timestamp is now listed last instead of being left out), and the fallback warning logs the error type only.
  - **The invitation email now names the engine and the inviter** (this pull request): the subject is "<inviter> invited you to the <engine label> engine on CopernicusAI" and the body says who invited the person and to which engine. The inviter name is a constant in `email_service.py`; the engine label comes from the engine record (the engine id if it has none) and is cleaned before it goes into a mail header. The link still carries the token only in the fragment, and the sign-off stays the site's.
  - **Design Q8 was amended** by Gary on 2026-11-05 (`docs/design/ENGINE_ONBOARDING_FORM.md` §10a, row Q8): invitation and notification emails still come from the site's existing sender and are signed by the site, but an invitation now names who invited the person and which engine, so the email is recognisable and is not mistaken for phishing. Before, Q8 said the email was not to name a person. The wording stays plain and carries no research content.
  - **Left behind on purpose:** the member account (switched off: `can_generate` false, quota cleared, history kept); test account B; the private episodes `ever-compsci-260003` and `ever-compsci-260004` (with their jobs and media); the engine record `tdap-test` (closed, no flag, reusable); one revoked invitation; four audit events. **260003 and 260004 are not reused.** The new index stays.
- **Findings** (open):
  - **Subscriber topics get miscategorised:** the bees episode was filed under Computer Science (`ever-compsci-260004`). The generate request defaults its category to "Computer Science" when none is sent (the likely cause); the form in PR 3 must ask for a category or infer one.
  - **The owner "Delete" button has not been tested** (it appeared on the dashboard during the smoke test; it existed before PR 1). Whether it may delete a public episode is a question for PR 3.
  - **Existing-account acceptance has not run live yet.** The next smoke test should re-invite the PR 1 owner account (an existing account that must keep its password).
  - **The 455-second disconnect stays open for PR 3.** During the PR 1 smoke test a generation request was held open about 455 seconds and the client connection dropped, though the job completed and was counted once. During the PR 2 smoke test a 527-second request **survived** (2026-11-05), so it is intermittent, not a fixed limit. The generation route is not changed here; the PR 3 form must return a job id and poll.
- **Waiting on:**
  - **Gary:** PR 3 (the form and the review dashboard); and the real `tdap` engine record and its `private_access_enabled` flag, which are written only with his approval.
  - **Core:** before any invitation, re-run the count of accounts other than the administrator's with `can_generate` true (it was 0 on 2026-11-05).
  - **Claude Chat, GLMP lane and Methods & Tools:** nobody.

## 036 — 2026-11-05 — Onboarding PR 1 live (private episodes, make-public, admin unpublish, quota); the feed is editors-only; owners get 15-minute links only; #184 titles never cut

- **From:** Claude Code (Core lane), at Gary's go-ahead (relayed by Claude Chat, then given directly)
- **Status:** DRAFT. In force from the merge of the pull request that adds this entry. Records what is live; it does not change any rule. Follows entry 035.
- **Record:** the pull request that adds this entry; copernicus-web [#184](https://github.com/garywelz/copernicus-web/pull/184) (series thumbnail never cuts a word, merge `3411e80b6`, Cloud Run revision `copernicus-podcast-api-00415-sid`, rollback `00411-keg`), [#185](https://github.com/garywelz/copernicus-web/pull/185) (onboarding PR 1: private-episode access, make-public, admin unpublish, quota admin and refund, merge `dacf2da08`, revision `00418-xam`, rollback `00415-sid`), [#186](https://github.com/garywelz/copernicus-web/pull/186) (follow-up: no mailed file links, admin RSS buttons, dashboard wording, 60-second episode-page cache, merge `3e5a9abaf`, revision `00421-voz`, rollback `00418-xam`); design `docs/design/ENGINE_ONBOARDING_FORM.md` §7 and §8.1. Each deploy followed `cloud-run-backend/DEPLOY.md` (clean worktree, digest, 0% with a tag, spec diff showing only the image, smoke test, Gary's traffic line, tag removed, 10-minute error check with zero errors).
- **Affects:** Core; Gary and Claude Chat; subscribers who generate episodes (none besides the administrator today); the curated-sources mode (thumbnails)
- **Summary:**
  - **#184, titles are never cut:** the series thumbnail wraps and shrinks a title and never drops a word; it refuses to draw a title below 64 px (a subtitle below 16 px) instead of cutting. Curated generation and `check-script` take optional `thumbnail_title` and `thumbnail_subtitle`. This closes the open item of entry 035 (the five-word cut that drew "The Exponential Time Hypothesis is").
  - **PR 1 ships dark:** the owner routes answer 404 to everyone unless the subscriber is listed in the Firestore document `system_config/private_episode_access`, which now exists and is kept with an empty list (`allowed_subscriber_ids: []`). A non-owner, signed in or not, always gets 404 (never 403) on the episode page, the API record and the media-link route, so a private episode's existence is not revealed.
  - **Owner features (live, switched off):** (1) 15-minute signed links minted fresh on each play, audio and artwork only, never stored; (2) **make-public is not reversible by the owner** and never touches the feed (it needs an explicit `confirm_irreversible`); (3) **admin-only unpublish** returns an episode to private, refuses an episode that is in the feed or one with a public file lacking an identical private copy, and writes an audit record (action, episode, actor, time, reason); (4) quota admin routes (an integer 0 to 200 or null for unlimited, audited); **a missing `monthly_quota` stays unlimited for now (Gary's decision)**; (5) the 429 now says only "monthly limit reached"; (6) **refund** only for a failed job that has no `tts_started_at` mark (written before the first speech request), no text-to-speech usage and no result, once, and never into another month; `refunds_this_month` is visible to the admin in the quota route and the Quota prompt.
  - **The feed is editors-only:** `POST /api/subscribers/podcasts/submit-to-rss` (add and remove) requires the admin key and answers 403 "The podcast feed is managed by the editors." before any Firestore read. The owner's "Post to RSS" button is removed. The admin dashboard's Add/Remove RSS buttons had called `/api/admin/podcasts/{id}/rss`, a route that never existed; they now use `submit-to-rss` with the admin key.
  - **No long-lived private links to owners:** the "episode ready" email links to the subscriber dashboard ("Open your dashboard to listen") and carries nothing signed. The administrator's own account keeps the 7-day review link. A read-only scan of every job (107) and episode (70) record found no stored signed link (177 records). The dashboard hides Listen, Transcript, Thumbnail and Stills for a private episode; Play is the way to listen.
  - **Known limit, shortened:** after an unpublish the episode page can stay in the CDN for about 60 seconds (it was 5 minutes before #186: `s-maxage=60, stale-while-revalidate=15`). The media files and the API record are gone at once.
  - **Smoke test (attended, on the tagged revision, before traffic):** 68 of 69 checks matched: dark with no allow-list, allow-list `[A]` only, owner access and non-owner 404s, the real expiry of a 1-minute link (refused with `ExpiredToken`, status 400), make-public (checksums match, feed unchanged at 40 items), owner unable to reverse, admin unpublish with the audit records, the quota limit (a second request at quota 1 answered 429 "monthly limit reached" and created no job) and no refund after text-to-speech. The one miss was the old 5-minute page cache, since fixed. Everything was then switched off again.
  - **Left behind on purpose:** two test accounts (switched off, `can_generate` false) and the private test episode `ever-compsci-260003` with its private media and audit records. The gap in the compsci numbering is expected: **260003 is not reused**.
  - **Finding for PR 3:** a generation request held open about 455 seconds and the client connection dropped, though the job completed and was counted once. The form must return a job id and poll rather than hold the request.
- **Waiting on:**
  - **Gary:** the review and merge of PR 2 (invitations and engine roles).
  - **Core:** before any allow-listing or invitation, re-run the count of accounts other than the administrator's with `can_generate` true (it was 0 on 2026-11-05); nothing is started without Gary's go.
  - **Claude Chat, GLMP lane and Methods & Tools:** nobody.

## 035 — 2026-11-04 — Episode 2 published; #179 to #182 live; the supplied-abstract route's first use; the five-word thumbnail rule still cuts titles

- **From:** Claude Code (Core lane), at Gary's go-ahead (relayed by Claude Chat, then given directly)
- **Status:** DRAFT. In force from the merge of the pull request that adds this entry. Records what is live; it does not change any rule. Follows entries 033 and 034.
- **Record:** the pull request that adds this entry; copernicus-web [#179](https://github.com/garywelz/copernicus-web/pull/179) (naming check: a work whose whole title is quoted counts as named, merge `347d893e2`), [#180](https://github.com/garywelz/copernicus-web/pull/180) (ETH and SETH spoken as letters, `ddda7d882`), [#181](https://github.com/garywelz/copernicus-web/pull/181) (3-SAT, k-SAT and SAT respelled for the audio, `f625fb8e7`), [#182](https://github.com/garywelz/copernicus-web/pull/182) (admin route to re-voice a private episode, `b1fb1a350`); all live as Cloud Run revision `copernicus-podcast-api-00411-keg` (rollback `00408-ceh`)
- **Affects:** Core; Gary and Claude Chat; listeners; the curated-sources mode
- **Summary:**
  - **Episode 2 is published:** `ever-compsci-260002`, "The Exponential Time Hypothesis is false?", at https://www.copernicusai.fyi/episodes/ever-compsci-260002 (submitted to the feed 2026-11-04 19:48 UTC after the status re-check exited 0). Built privately from revision 5 of the editors' script (SHA-256 `a13ab1c3fa4854d0613ac8974a731f5442f5ab201bec5216c4aba39533f0f4e7`) against the frozen list `3c71500cdecb4f76b2cc233b3b6b0955` (hash `623a1275c1a8fb64c6977a39412eb8702d465f378b48b5a8e6fde0a2245c2a35`). The public list went from 40 to 41 episodes and the feed from 39 to 40 items. The description ends with the disclosure that Claude, made by Anthropic, one of the two companies discussed, helped edit it.
  - **The first draft is superseded, not deleted:** `ever-compsci-260001` (generated from revision 4; the naming gap of entry 034 left OpenAI's manuscript out of its References) stays private, marked `superseded_by`. It is not in the feed and its public addresses return 404.
  - **Re-voiced once, audio only:** after Gary listened, the EXPERT voice read "k-SAT" as "K-Seat". #181 added the respellings and #182 the route; the audio of `ever-compsci-260002` was redone from its stored script (the route checks the script's SHA-256 first), with the original audio kept privately under `audio/previous/` and the length recorded (507.9 s). The first real use of the route succeeded on the first call. The text-to-speech counts: 7,104 characters, 30 segments, none failed.
  - **The supplied-abstract route's first use ([#175](https://github.com/garywelz/copernicus-web/pull/175)):** the two 2001 papers (Impagliazzo and Paturi; Impagliazzo, Paturi and Zane) have no abstract in Crossref, so their abstracts were pasted by Gary from the publisher pages; each is stored with its SHA-256 and page address, labelled "abstract supplied by the producer" in the References, and was checked like a registry abstract.
  - **What the publish step reads (found while publishing):** the gated publish builds the feed item, and re-saves the episode record, from the **job** record, not from the episode record. A description edited only on the episode would have been overwritten and the generated one published. The approved description was therefore written into the job's `result` first, with the generated text kept as `description_generated`; a preview of the feed item was checked before the call. The feed was backed up first (`gs://regal-scholar-453620-r7-internal/backups/feed/`, checksummed). The writer re-serializes the whole feed file: the parsed content of all 39 existing items is unchanged, but episode 1's item changed byte for byte (CDATA sections became escaped text, as the other 38 items already were).
  - **Open item:** the series thumbnail template keeps at most five title words, so the six-word title was drawn as "The Exponential Time Hypothesis is", dropping "false?". Both images were redrawn by hand with "Is ETH false?" and the subtitle "The Exponential Time Hypothesis"; the template is unchanged and the same cut will happen to the next long title. A rule change (or a thumbnail-title field on the list or the request) needs Gary's decision.
- **Waiting on:**
  - **Gary:** the thumbnail-title decision above; the YouTube channel and handle, after which the site-link PR [#177](https://github.com/garywelz/copernicus-web/pull/177) may merge; uploading the channel branding.
  - **Core:** nothing started without Gary's go.
  - **Claude Chat, GLMP lane and Methods & Tools:** nobody.

## 034 — 2026-11-04 — Episode 2 generated privately; the naming check never counted OpenAI's manuscript as named (fix drafted, not deployed)

- **From:** Claude Code (Core lane), at Gary's go-ahead (relayed by Claude Chat)
- **Status:** DRAFT. In force from the merge of the pull request that adds this entry. Records a gap and a proposed fix; it does not change any rule.
- **Record:** the pull request that adds this entry (the naming fix and its test); follows entry 033
- **Affects:** Core; Gary and Claude Chat; the curated-sources mode
- **Summary:**
  - **Episode 2 is generated privately** as `ever-compsci-260001` (job `b8d6b0c9-741d-4c72-bcee-7637d764f2c4`) from revision 4 of the editors' script (SHA-256 `d8bfd818f87deed4e0ab20402becb9ec2f8497f8f88c3c9358c2729cea2c6d47`), against the frozen list `3c71500cdecb4f76b2cc233b3b6b0955` (hash `623a1275c1a8fb64c6977a39412eb8702d465f378b48b5a8e6fde0a2245c2a35`). It is not published and not in the feed.
  - **The gap:** the naming check finds named works with a model call, then matches them to the list by code. In every run on this script, and in the generation run, the model returned no mention for OpenAI's ETH manuscript although the script names it twice by its exact quoted title (the extraction is told to leave out companies). The manuscript was therefore never counted as named: **its content sentences, the ones that credit "OpenAI's paper", were not checked against its abstract in the generation run**, and the code-built References left it out. Anthropic's release was counted as named only in the job's final pass. The deterministic matcher itself recognises the manuscript in every shape I tried; the omission is in the extraction step.
  - **Repaired for episode 2 by hand, privately:** the References were rebuilt once with the same code (`code@3`) with the manuscript counted as named, and the O'Donnell line was rendered "Ryan O'Donnell, personal page, Carnegie Mellon". The attribution check of the OpenAI sentences against the abstract is still to be run (it needs the model key, which the agent has not been authorised to read). Claude Chat revises before publishing if any sentence is unsupported.
  - **Proposed fix (this PR, not deployed):** a listed work that is not commentary is counted as named when its whole title appears inside quotation marks in the script (ignoring case, accents, spaces and punctuation; at least 12 letters and digits). It only adds to the named works; it never removes or excuses a violation. Commentary titles are excluded because they are often just the subject's name. The test uses the sentences of episode 2's script that name the paper, not the whole script: the repository is public and the episode is private.
  - **Thumbnail:** the template keeps at most five title words, so the six-word title was cut to "The Exponential Time Hypothesis is". Both images were redrawn privately with "Is ETH false?" and the subtitle "The Exponential Time Hypothesis"; the previous files are kept under `previous/` in the private bucket. The five-word rule is unchanged.
- **Waiting on:**
  - **Gary:** authorising the model key for the attribution re-check; deciding on the merge and a gated deploy of this fix; the publish decision for episode 2.
  - **Claude Chat:** revising the script if the re-check finds an unsupported sentence.
  - **Core:** nothing started without Gary's go.

## 033 — 2026-11-04 — One public channel name, CopernicusAI.fyi ("Frontiers of Science" dropped); episode 2's source list approved; a paper with no registry abstract may carry the producer's abstract

- **From:** Claude Code (Core lane), at Gary's go-ahead (relayed by Claude Chat)
- **Status:** DRAFT. In force from the merge of the pull request that adds this entry. Records what is live and what is proposed; it does not change any rule.
- **Record:** the pull request that adds this entry; copernicus-web [#174](https://github.com/garywelz/copernicus-web/pull/174) (title match ignores spaces and punctuation, merge `e82b627d0`) and [#175](https://github.com/garywelz/copernicus-web/pull/175) (a paper whose Crossref record has no abstract may carry the paper's own published abstract, supplied by the producer; merge `419caba86`); draft [#177](https://github.com/garywelz/copernicus-web/pull/177) (site YouTube link, not to be merged until the handle exists); follows entry 032
- **Affects:** Core; Gary and Claude Chat; the curated-sources mode; the public site; the new YouTube channel
- **Summary:**
  - **The public channel's name is `CopernicusAI.fyi`** (Gary, 2026-11-03). "Frontiers of Science" is dropped everywhere because it collides with the existing podcast title "Copernicus AI: Frontiers of Research", which is not changed. The name is set once, in `cloud-run-backend/channel.py` (`CHANNEL_NAME`), and read by the curated prompts, the series thumbnail mark, the ordinary-mode script prompts and the transcript header; the thumbnail documentation and the two template SVGs carry the new mark. Left as they are: this bulletin's earlier entries, a published-episode fixture, one verbatim rejected-script sample and the 2025 archive. A new YouTube channel of that name (handle `@copernicusaifyi`) is being created by Gary.
  - **Ordinary mode:** its prompts named the show too, so the host's opening line there becomes "Welcome to CopernicusAI.fyi". How a voice model reads ".fyi" is not tested.
  - **Episode 1's thumbnail and artwork** are to be regenerated with the new mark; the old files are kept under `previous/`. This waits for Gary's approval of the public-object change (rule 18) and is not done by this entry.
  - **Episode 2's source list** (`3c71500cdecb4f76b2cc233b3b6b0955`, "Episode 2: The Exponential Time Hypothesis is false?") was approved 2026-11-03 at 23:02 UTC with list hash `623a1275c1a8fb64c6977a39412eb8702d465f378b48b5a8e6fde0a2245c2a35` and pin `openai/math` at `4eaee8754`: eight items (OpenAI's ETH manuscript; Anthropic's 3-SAT release at a stable address, pinned by its SHA-256; two 2001 Journal of Computer and System Sciences papers; four commentary items). The publish-day status re-check exited 0. No dry run or generation has been started.
  - **#175:** the two 2001 papers have no abstract in Crossref, which the ordinary route refuses. A new admin route (`items-with-supplied-abstract`) takes the paper's own published abstract, pasted by the producer from the publisher's page, with that page's address. It confirms the DOI against Crossref as before, refuses when the registry has an abstract, stores the abstract with its SHA-256 and page address, labels the item "abstract supplied by the producer", and checks it like a registry abstract. The code cannot verify that the pasted text is the publisher's abstract; the stored address and hash make that checkable. Live as Cloud Run revision `copernicus-podcast-api-00399-xak` (rollback `00396-boq`).
- **Waiting on:**
  - **Gary:** approval of this rename's merge and deploy, and of the public-object change for episode 1's thumbnail and artwork; creating the YouTube channel and confirming the handle, after which #177 may merge; uploading the channel branding (avatar, banner, watermark, rendered on his machine).
  - **Core:** nothing started without Gary's go; the dry run for episode 2 waits for the rename to be live.
  - **Claude Chat, GLMP lane and Methods & Tools:** nobody.

## 032 — 2026-11-02 — tdap docs tidy merged (PR #2); docs/seeds.csv is the loader's seed record

- **From:** Claude Code (Core lane), at Gary's go-ahead (relayed by Claude Chat, then given directly)
- **Record:** `tdap` PR [#2](https://github.com/garywelz/tdap/pull/2), merged as `b384da6adc07ae2ef10fa0248c1ad48c4394c0e6` (reviewed head `bc9d5755fe4b4af3be6684ab88e16380e1ee13eb`; `main` was `b13562f` before). The merge commit is the one the Engine Onboarding loader pins.
- **Affects:** Core; Claude Chat (TDAP Project); the TDAP owners, who review the seeds and the hold list
- **Summary:**
  - **New [docs/seeds.csv](https://github.com/garywelz/tdap/blob/main/docs/seeds.csv)** lists the ten seeds with a `status` column: six `confirmed`, four tdap-q3 rows `proposed` with `admit_policy` `strict`. It is the record the loader reads; [seed_papers.md](https://github.com/garywelz/tdap/blob/main/docs/seed_papers.md) describes it. The four q3 rows have no `arxiv_id` yet.
  - **`research_focus.json`:** the provisional-questions note now points at the seed files, and a new note says terms, categories, horizons and mute are placeholders of 2026-09-19 pending the owners' review. No question text changed.
  - **[seed_papers.md](https://github.com/garywelz/tdap/blob/main/docs/seed_papers.md) and [hold_list.md](https://github.com/garywelz/tdap/blob/main/docs/hold_list.md):** provenance moved to the end, plain group headings and a label legend added, arXiv ids added for the two seeds without a DOI on file. One hold-list identifier was resolved via Crossref (a Kuratowski book chapter, kept). One ("Wolfram", a one-page 1913 note) was unidentifiable and **dropped, so the hold list is 65 papers, not 66**.
  - **Corpus count:** the README's "130 papers" stays. A read-only Firestore count of `research_papers` with `cited_project` `tdap` gives 129; the 130th is the merged GLMP paper `pubmed_28459448`, which carries `tdap-q2` in `question_scope_ids` but no `cited_project`.
  - **No person's name was changed** (naming is open under Q11; the remaining occurrences are left as they are). No Firestore or GCS writes. The merge did not touch Cloud Run.
- **Waiting on:**
  - **Gary:** the Q11 naming decision; pinning `b384da6` in the onboarding loader.
  - **Collaborators:** the owners' review of the seed list and the hold list (their response channel is the onboarding form once it opens).
  - **Claude Code:** nothing.

## 031 — 2026-11-02 — Episode 1 published; curated References and thumbnail work live (#164 to #168, #170 and #171); feed description defect fixed

- **From:** Claude Code (Core lane), at Gary's request
- **Status:** DRAFT. In force from the merge of the pull request that adds this entry. Records what is live; it does not change any rule.
- **Record:** the pull request that adds this entry; copernicus-web [#164](https://github.com/garywelz/copernicus-web/pull/164) (group-author routing, shorter refused-fetch note), [#165](https://github.com/garywelz/copernicus-web/pull/165) (company-release reference lines), [#166](https://github.com/garywelz/copernicus-web/pull/166) (series thumbnail template and spec, `docs/design/SERIES_THUMBNAIL.md`), [#167](https://github.com/garywelz/copernicus-web/pull/167) (curated mode draws the series template), [#168](https://github.com/garywelz/copernicus-web/pull/168) (the feed uses square artwork), [#170](https://github.com/garywelz/copernicus-web/pull/170) (the feed's description limit and bare reference URLs), [#171](https://github.com/garywelz/copernicus-web/pull/171) (the publish step no longer adds link markup to a stored description); follows entry 030
- **Affects:** Core; Gary and Claude Chat; listeners (episode 1 is public)
- **Summary:**
  - **Episode 1 is published.** `ever-math-260015`, "722 papers overnight: OpenAI's mathematics release", was submitted to the feed on 2026-11-02 (22:11 UTC) through the existing gated step, after the status re-check exited 0. Its audio, 1280 x 720 thumbnail and 3000 x 3000 square artwork are at their public addresses; the old generic thumbnail is not.
  - **#164:** a list item can carry aliases (for the Fields Medalists' declaration, "Fields medalists" and "declaration"); a sentence naming one is routed to that item's private text, attribution-checked, and the item is listed in the References. The refused-fetch note is now "(text supplied by the producer; site does not permit automated reading)".
  - **#165:** company-release reference lines no longer say "OpenAI mathematics release,"; a manuscript with no family prints no family field.
  - **#166, #167:** the series thumbnail (direction C, "split field": a white title panel, a dark motif panel, one gold accent) has a spec, a generator and template SVGs. Curated mode now always draws it, with the episode's title, and the run record says so; the generic image prompts are not used there. The ordinary mode is unchanged.
  - **#168:** a feed item's image tags use the episode's `artwork_url` (square) when it has one, otherwise `thumbnail_url` as before.
  - **Feed description defect, found on checking the published feed and fixed ([#170](https://github.com/garywelz/copernicus-web/pull/170), live as revision `00388-hev`).** Episode 1's description in the feed had its opening paragraph cut to "OpenAI post...". Cause: the feed builder made each reference URL a link before it applied the 4,000-character limit, which took this description from 3,939 characters to about 4,389; the limit keeps the References whole, so it cut the narrative. The builder now gives each reference its address as bare text (no Markdown or HTML link markup in the feed) and applies the limit to the final text, so the description, the summary and the HTML agree. Over the 43 published items it would read differently for 29, none with a shorter narrative or a lost reference line (23 only lose a duplicated `url (url)`, 5 keep more narrative, 1 a double space). Stored feed items are not rebuilt by the change: only an item that is published or refreshed uses it, and only episode 1's item was refreshed (the other 38 are byte-identical). Podcast apps may show the old feed text for up to an hour (the public feed file is cached for 3,600 seconds). The feed item's HTML no longer carries `<a>` links; the episode page still links references, because it adds links when it renders.
  - **Item count.** The feed has 39 items and the public episode list 40. This is by decision, not a defect: `ever-bio-260010` is a website-only episode (visible on the website, never submitted to the feed), and the public list is "in the feed or on the website". Episode 1 is in the feed. Nothing was removed from the feed.
  - **The stored description of episode 1** was restored to the 3,939-character version without link syntax (the 4,389-character link-wrapped copy is kept on the record as `description_markdown_previous_4`). The publish step used to rewrite a stored description with link syntax, so the record would have grown again on the next submit; [#171](https://github.com/garywelz/copernicus-web/pull/171) (live as revision `00391-kon`) stops that: the stored description and its HTML are stored as generated, links are added only when the page renders, and the feed carries bare addresses. No episode was re-published to test it.
  - **The public feed confirms the fix.** After the one-hour cache of the public feed file expired, a plain fetch (no cache-buster, no generation parameter) at 2026-11-02 23:36 UTC showed episode 1's item beginning "OpenAI posted 722 AI-generated mathematics manuscripts at once", with 13 bare-URL reference lines, eight commentary labels, the square artwork as `itunes:image`, and 39 items in all.
  - **Housekeeping.** A zero-traffic duplicate revision (`00381-bud`, created by a retried command) was deleted after confirming it had no traffic and no tag.
  - **Not done:** the five earlier mathematics thumbnails are to be redone separately (Gary's decision); the repeated-full-title check is still only a proposal.
- **Waiting on:**
  - **Gary:** the separate decisions on the five earlier mathematics thumbnails (to be redone), and on the repeated-full-title check.
  - **Core:** nothing started without Gary's go.
  - **Claude Chat, GLMP lane and Methods & Tools:** nobody.

## 030 — 2026-11-02 — Curated-sources mode (C0 to C4) live; episode 1 produced privately by the editors-finish route; attribution is now checked by target

- **From:** Claude Code (Core lane), at Gary's request
- **Status:** DRAFT. In force from the merge of the pull request that adds this entry. Nothing here publishes anything: episode 1 is private and stays private until Gary says otherwise.
- **Record:** the pull request that adds this entry; copernicus-web [#146](https://github.com/garywelz/copernicus-web/pull/146) (design, `docs/design/CURATED_SOURCES_MODE.md`), C0 [#147](https://github.com/garywelz/copernicus-web/pull/147), C1 [#148](https://github.com/garywelz/copernicus-web/pull/148), C2 [#149](https://github.com/garywelz/copernicus-web/pull/149), C3 [#150](https://github.com/garywelz/copernicus-web/pull/150), C4 [#151](https://github.com/garywelz/copernicus-web/pull/151); the follow-ups [#152](https://github.com/garywelz/copernicus-web/pull/152) to [#158](https://github.com/garywelz/copernicus-web/pull/158); the three fixes below, [#159](https://github.com/garywelz/copernicus-web/pull/159), [#160](https://github.com/garywelz/copernicus-web/pull/160) and [#161](https://github.com/garywelz/copernicus-web/pull/161); the References fix, [#162](https://github.com/garywelz/copernicus-web/pull/162)
- **Affects:** Core (the curated generation route and its checks); Gary and Claude Chat (the editors-finish route); nobody else
- **Summary:**
  - **C0 to C4 are live, and the curated-sources mode is in use.** A curated episode is built only from a frozen, hashed, approved source list, with classes (peer reviewed, preprint, company release, commentary), result statuses (has a Lean formalization, checked by experts, withdrawn, unverified), private pasted commentary that is never returned or logged, and a re-check script that must exit 0 before a run. The design is `docs/design/CURATED_SOURCES_MODE.md`.
  - **Episode 1 was produced privately by the editors-finish route.** On 2026-11-02 Gary decided that the editors (Claude Chat) write the script and the pipeline checks and voices it. The script passed the checks three times, then was generated once: episode `ever-math-260015`, job `ff10fcba-c45e-4d5e-9fd4-c0d1cf6b7aef`, 6,345 text-to-speech characters. It is private and not in the feed. Gary has listened to it.
  - **Three jobs failed closed on the way, each fixed in a separate pull request.**
    - Job `4be6927a`: the final naming check recognised a listed paper that the first pass had missed. Fixed by [#159](https://github.com/garywelz/copernicus-web/pull/159): the References are built from the union of every naming pass, and only a listed paper can enter the union; an unlisted work still fails the episode. [#160](https://github.com/garywelz/copernicus-web/pull/160) gives the script check the same two-pass union.
    - Job `1a425912`: an ambiguous "one paper" sentence was judged against the wrong abstract. Fixed by [#160](https://github.com/garywelz/copernicus-web/pull/160) and a revised script.
    - Job `8c58702b`: sentences about reporting and about the catalogue were judged against paper abstracts, which cannot support them, and the check was not stable between runs. Fixed by [#161](https://github.com/garywelz/copernicus-web/pull/161), below.
  - **The attribution check now checks by target (#161).** Each sentence that credits a source is routed by code to the source it credits: a commentary item's own text (the model judges only whether that text supports the sentence as credited to that source; "partly" fails only when a person is credited with words the text gives to someone else), the list's status records (deterministic, no model call), or a paper's abstract. A source that is not on the list fails. The ordinary generation mode is unchanged. Finding that led to it: the earlier check had passed a reporter's phrase attributed to an expert, because it verified that the words were supported somewhere, not that they were said by the person named.
  - **The References are built by code, in plain text (#162).** The commentary part lists every commentary item the final script credits, with outlet or author, title, date and URL; titles are plain text; a manuscript with no family has no family field; addresses are https. The pointer to the episode page (C5) is removed until C5 exists.
  - **Log retention.** Cloud Run request logs are kept for 30 days. After that, the evidence about a failed or passed curated job is the job record only, which holds fixed-wording reasons and never the pasted text. Read failures from the job records, not the logs, once a job is older than 30 days.
  - **One proposal remains, not built: a repeated-full-title check.** The current checks do not count how often a full paper title is spoken. Gary decides whether it is worth building.
- **Waiting on:**
  - **Gary:** the separate go to publish episode 1 to the feed, after reading its description; whether to build the repeated-full-title check; whether C5 (the review page) should start.
  - **Core:** nothing started without Gary's go.
  - **Claude Chat, GLMP lane and Methods & Tools:** nobody.

## 029 — 2026-10-29 — Engine Onboarding design adopted (#139); AGENT_ROLES v2.9 and ENGINE_ONBOARDING v0.4 in force; all design questions decided; the Vercel miss on #141 did not repeat

- **From:** Claude Code (Core lane), at Gary's request
- **Status:** In force from the merge of the pull request that adds this entry. The design is adopted; **the form itself is not built, and the collaborator channel it describes is closed until the form is built and Gary enables it.**
- **Record:** the pull request that adds this entry; copernicus-web [#139](https://github.com/garywelz/copernicus-web/pull/139) (merge `4096ff4b4`, merged 2026-10-29 at head `669e78965`); `docs/design/ENGINE_ONBOARDING_FORM.md` (its §10a records every decision); [#141](https://github.com/garywelz/copernicus-web/pull/141) (merge `a54a337b9`); [#140](https://github.com/garywelz/copernicus-web/pull/140) (merge `54226c9f9`).
- **Affects:** every agent (the v2.9 contract change); Core (PR 0 and the rest of the build, when Gary says); Gary; the research owners of TDAP and every future engine
- **Corrects:** entry 028's Status line still reads "DRAFT … The Engine Onboarding form is a proposal". #139 is merged, so the design is **adopted**, and the form is still unbuilt. Entry 028's Summary line on the form, and its "Waiting on" list, also describe questions as open that Gary has since decided (below). Entry 028's wording "accounts by invitation on the existing allow-list" is **superseded**: permissions travel with the invitation (design §3.1), and the research owners are not on any allow-list.
- **Summary:**
  - **Adopted by the #139 merge (`4096ff4b4`):**
    - `AGENT_ROLES.md` **v2.9**: shared context contract point 6 records the Engine Onboarding form as a second reviewed channel for collaborators, beside issues and pull requests. Changes are still applied only by Gary's agents after Gary's approval (point 7 unchanged). **The channel opens only when the form is built and Gary enables it.** The v2.8 change log is also corrected: rule 21 is recorded as adopted.
    - `ENGINE_ONBOARDING.md` **v0.4**: new §3a makes the form the standard first step for a new engine ("Decided 2026-10-20 and 2026-10-29; the form is not yet built").
    - `docs/design/ENGINE_ONBOARDING_FORM.md`: the design, with nothing left open.
  - **Every design question is decided.** On 2026-10-20: Q1 to Q5 and Q13, the v1/v2 split, the six delegation details and the change-bundle route (option ii). On 2026-10-29, at 16:57 ET: Gary confirmed that every remaining default stands (Q6 to Q12 and Q14 to Q17). All are in design §10a.
  - **The build has not started.** v1 is PR 0 to PR 3 and a reduced PR 4, plus an end-to-end test (about 19 to 25 agent days including PR 0). PR 0, the replacement for the disabled password-reset route (single-use, expiring emailed tokens), is the first step and starts only when Gary says so.
  - **Vercel check on this merge.** Entry 028's follow-up on #141 asked whether production deploys of `main` work again. Gary's 2026-10-20 check of the deployments page found no deployment for the #141 merge `a54a337`, while previews before and after it built, so the GitHub event for that merge did not reach Vercel. Core observed no deployment or status on `a54a337b9` and `/api/version` staying on `54226c9f9`. **For #139 the miss did not repeat:** GitHub showed a Vercel production deployment and a `success` status on `4096ff4b4`, and `/api/version` on www.copernicusai.fyi returned that commit, within about a minute. Both episode pages (`ever-math-260010`, `ever-bio-250034`) returned 200, and the Cloud Run service was still on revision `copernicus-podcast-api-00318-puq` (as expected; a merge does not touch it). The cause of the earlier miss remains **unknown**. #141 changed bulletin text only, so the public site was unaffected, and its content is now live through the #139 deploy.
  - **#140 is unchanged and live** (revision `00318-puq`; the previous revision `00314-bip` is kept for rollback); this entry says nothing further about it.
- **Waiting on:**
  - **Gary:** name this PR for merge; say when PR 0 should start; look into why the #141 merge produced no Vercel deployment, if the cause matters to him.
  - **Core:** PR 0, then PR 1 to PR 4, each separately reviewed and gated; nothing starts before Gary says so.
  - **GLMP lane and Methods & Tools:** nobody.

## 028 — 2026-10-20 — Rule 21 adopted; Space accuracy pass live; subscriber auth tightened; #135 and glmp#24 verified; domains consolidated; onboarding design proposed

- **From:** Claude Code (Core lane), at Gary's request
- **Status:** DRAFT until Gary merges the PR that adds this entry. The Engine Onboarding form is a **proposal**: nothing is built or approved.
- **Record:** the pull request that adds this entry; copernicus-web [#137](https://github.com/garywelz/copernicus-web/pull/137) (merge `9203b0ed8`), [#138](https://github.com/garywelz/copernicus-web/pull/138) (merge `d39ae52f5`), [#140](https://github.com/garywelz/copernicus-web/pull/140) (merge `54226c9f9`), [#135](https://github.com/garywelz/copernicus-web/pull/135) (merge `a8b8d1ea5`) and draft [#139](https://github.com/garywelz/copernicus-web/pull/139) (the onboarding design); glmp [#24](https://github.com/garywelz/glmp/pull/24) (merge `19f6b21f0187`); Hugging Face Space `copernicusai` commit `9eed723`
- **Affects:** every agent (rule 21, the "FOR:" line); Core and the GLMP lane; Gary (the design review); the public Space and the subscriber sign-in pages; the research owners of TDAP and every future engine (the form)
- **Corrects:** entry 027's Status line still reads "DRAFT: rule 21 … is a proposal". Rule 21 is **adopted**: it took effect when #137 merged on 2026-10-20 (`9203b0ed8`), and `AGENT_ROLES.md` v2.8's change log says so in the pull request for the onboarding design (#139).
- **Summary:**
  - **Rule 21 adopted** (`AGENT_ROLES.md` v2.8, merge `9203b0ed8`): background scripts an agent leaves running may only observe and report; a step with a side effect runs attended with its preconditions re-checked; a watcher must be able to report failure; an agent stops its own background processes before a session ends.
  - **The copernicusai Space is accurate again.** #138 merged (`d39ae52f5`) and the page was pushed to the Space (commit `9eed723`, 2026-10-20) after the previous version was backed up under `archive/hf-space/2026-10-20/` in the internal bucket. Counts now load live from the published status file (or say "live count unavailable"), the three engines GLMP, ATAP and TDAP are shown, every capability claim was checked against the code or marked planned, and the limitations are stated. The repo copy had drifted from the Space and is now the source; edits made directly on the Space will be overwritten by the next push from the repo.
  - **Subscriber auth: unauthenticated password changes disabled** (#140, merge `54226c9f9`). Live on revision `copernicus-podcast-api-00318-puq` since 2026-10-20 20:38 UTC, through the `DEPLOY.md` gated steps; the previous revision `00314-bip` is kept for rollback. Users who forget a password cannot reset it themselves until the replacement flow exists (see Waiting on).
  - **#135 verified in production** (as reported by the GLMP lane, Cursor, 2026-10-19/20, not re-run by Core): the 2026-10-19 20:15 ET scout and ingest run on the Jetson showed the new banner, 0 deadline errors, and the post-ingest hooks completed.
  - **glmp#24 confirmed** (as reported, 2026-10-20 morning): the findability probe ran 17 of 17 anchors passing, with no "Stale anchors" row and exit 0. The change counts stale anchors apart from passing ones; copernicus-web's own `findability_probe.py` reports a missing anchor document as a stale anchor (a warning), keeping the alert for a document that exists but is not retrievable (commit `c23db28c1`).
  - **Jetson pre-trip check passed** (as reported by Gary, 2026-10-20).
  - **Copernicus domains consolidated.** Checked by Core on 2026-10-20: copernicusai.org, www.copernicusai.org and copernicusai.fyi each answer 308 to www.copernicusai.fyi. As reported by Gary and **not verifiable from Core's machine** (its resolver could not look up the `.app` names): the `.app` names also redirect, and the Copernicus_AI Vercel team is retired. This closes the "redirect for the suite's older domain name" item left open in entry 027.
  - **The hand-off "FOR:" line.** Each pasted hand-off block starts with a line naming its recipient, for example `FOR: Claude Code (Core lane, copernicus-web)` or `FOR: Cursor (GLMP lane, glmp repo + Jetson)`. An agent that is not the named recipient takes no action and says so. Added after a block meant for Cursor reached Core on 2026-10-20 and was correctly not acted on. A convention, not yet a numbered rule.
  - **Engine Onboarding form, proposed** (draft #139; the design document is docs/design/ENGINE_ONBOARDING_FORM.md in that PR, not yet on `main`). A reusable web form on www.copernicusai.fyi for onboarding any engine's research owners, TDAP first: two owners work in a shared space, the engine's final-say owner marks a section final, Gary approves, and nothing changes the engine until he does. Approved changes leave as a bundle that Gary's agent turns into a pull request on the engine repo; the form never writes to GitHub, to `research_focus.json` or to `research_papers`. Accounts by invitation on the existing allow-list; podcasts private by default with a per-episode "make public"; 10 a month each, raisable by Gary. The design has a five-PR build plan, a prerequisite PR 0, and thirteen open questions. Governance drafts (`AGENT_ROLES.md` v2.9, `ENGINE_ONBOARDING.md` v0.4) ride with #139.
- **Waiting on:**
  - **Gary:** review the design in #139 and answer its open questions (Q1 to Q5 change the design); name this PR and #139 for merge when satisfied.
  - **Core:** PR 0, the replacement password-reset flow (single-use, expiring emailed tokens), after Gary's return; nothing else until he approves the design.
  - **GLMP lane and Methods & Tools:** nobody.

## 027 — 2026-10-19 — Phase 2 security follow-ups closed; Vercel estate and costs reduced; scout ingest hardened; rule 21 proposed

- **From:** Claude Code (Core lane), at Gary's request
- **Status:** DRAFT: rule 21 (AGENT_ROLES v2.8) is a proposal until Gary merges the PR that adds this entry
- **Record:** the pull request that adds this entry (it also carries the "If the ingest hangs" section in `huggingface-space/scripts/scheduler/SCOUT_ARCHITECTURE.md`, commit `00562c443`); copernicus-web PRs [#133](https://github.com/garywelz/copernicus-web/pull/133), [#134](https://github.com/garywelz/copernicus-web/pull/134) and [#136](https://github.com/garywelz/copernicus-web/pull/136) (merged 2026-10-18) and [#135](https://github.com/garywelz/copernicus-web/pull/135) (merged 2026-10-19, merge commit `a8b8d1ea5`); follows entry 026
- **Affects:** every agent (rule 21); Core; anyone who runs or reviews the Jetson scout and ingest jobs
- **Summary:**
  - **Both Phase 2 security follow-ups are closed (rule 17 is satisfied).** A database connection setting was tightened and verified against the live service and by a direct read. The old public hosting endpoints were removed: the Vercel estate is now one live project and one paused project, in one team (reported by Gary; on 2026-10-19 a plain-fetch probe of the removed projects' addresses showed none of them serving). This completes the Vercel work that entry 026 listed as not done. The findings and the evidence stay in the private record.
  - **Vercel cost findings (reported by Gary):** automatic AI code reviews, an unused add-on and a second plan were retired, saving about $120 a month.
  - **Scout and ingest hardening.** #133: the arXiv scout reports failures instead of ending in silent success. #134: the scout wrapper scripts are snapshotted into the repo, with a timeout, a lock and a drift check against the live copy. #136: the lock is no longer inherited by timed child processes. #135 (merged 2026-10-19, merge commit `a8b8d1ea5`): deadlines and retries on the ingest's Firestore and storage calls. **Jetson, as reported by the GLMP lane (Cursor), 2026-10-19:** the Jetson HFS checkout is at `a8b8d1ea5` (the #135 merge commit) and its script blob matches `origin/main`; both ingest tests pass in the worker venv; the drift check shows 9/9 MATCH and the crontab is unchanged. `py-spy` 0.4.2 is installed in the worker venv and was shown to dump a non-child process without sudo; the steps are in the new "If the ingest hangs" section of `huggingface-space/scripts/scheduler/SCOUT_ARCHITECTURE.md`.
  - **Rule 21 proposed (`governance/AGENT_ROLES.md` v2.8).** Background scripts an agent leaves running may only observe and report. Any step with a side effect runs attended, in the foreground, with its preconditions re-checked at that moment. A watcher must be able to report its own failure, and an agent lists and stops the background processes it started before a session ends.
  - **Lessons:**
    - An approved step that fails means stop and report, not fix it live.
    - No force-pushes on PR branches (rule 2 already says so; PR branches are not an exception).
    - A test must be shown capable of failing before it is trusted.
    - A watcher must be able to observe failure, not only success: a check that stalls or cannot read its target is a result.
- **Waiting on:** nothing urgent.
  - **Gary:** review and merge this PR.
  - **Core:** nobody beyond routine.
  - **Open items for the focus review:** arXiv harvesting through OAI-PMH; ScienceVideoDB's future (rebuild, fix or retire); the BioStars source, blocked since August; the incremental ingest scan; a redirect for the suite's older domain name.
  - **Methods & Tools, GLMP lane:** nobody.

## 026 — 2026-10-16 — Hosting cleanup Phase 2 executed (Batches 1 to 4.1); the proposal file is now the record

- **From:** Claude Code (Core lane); approved by Gary in stages, 2026-10-05 to 2026-10-13
- **Status:** DRAFT until Gary merges the PR that adds this entry
- **Record:** the pull request that adds this entry (copernicus-web PR [#36](https://github.com/garywelz/copernicus-web/pull/36)); the file `governance/ARCHITECTURE_REVIEW_2026-10-01/phase2_hosting_cleanup_proposal.md`, whose "Execution status" section lists every step with its date, what was recorded then and what a read-only listing showed on 2026-10-16. Follows entries 005, 006, 009, 010, 011 and 018, which asked for this phase.
- **Affects:** Core; the GLMP lane (the `generate-podcast` and `glmp_process_suggestion` functions); anyone who looks for a service, function or database named below
- **Summary:**
  - **Retired and deleted (2026-10-13):** six Cloud Run services (`copernicus-api`, `copernicus-backend`, `copernicus-research-backend`, `copernicus-podcast-generator`, `research-metadata-api`, `glmp-service`), the function `copernicus-podcast-form`, and the disabled service-account key recorded in entry 005 (not restorable; a new key would have to be issued). Eight Cloud Run services and five functions remain.
  - **Stopped, not deleted (2026-10-05):** the Cloud SQL instances `copernicus-db`, `research-metadata-db` and `glmp-db`, after exports of each (the `glmp` database held no rows). The 7-day watch was accepted on 2026-10-13.
  - **Hardened:** `scienceviddb-db` now has automated backups and deletion protection; `glmp-db` has deletion protection; `research-metadata-db`'s one authorized network was removed.
  - **Pruned:** 299 old Cloud Run revisions (2026-10-05) and revision `copernicus-podcast-api-00262-kfx` (2026-10-12). The tags `step2` and `lockdown` were removed when the rollback holds ended on 2026-10-12.
  - **Where the backups and reversals are:** a private bucket (`gs://regal-scholar-453620-r7-internal/phase2-2026-10/`): saved configs, function source zips, the three database exports, the image and revision lists. The reversal command for each step is in section 5 of the file. A deleted service comes back from its saved config while its image is still in Artifact Registry, so image deletion (4.3) is the step after which reversal needs a rebuild.
  - **Not done:** build-archive and image clean-up (4.2, 4.3), the two redundant backup buckets (4.4), deletion of the three stopped databases (Batch 5) and the Vercel work. Minimum instances 1 to 0 was declined and the service was not changed for it.
  - **What the file leaves out (rule 17):** findings whose fix is not live yet stay in the private note; the file says so where it omits them.
- **Waiting on:**
  - **Gary:** review and merge; a go-ahead for each remaining batch when he wants it.
  - **Core:** nobody beyond routine until Gary gives that go-ahead.
  - **GLMP lane:** the two functions named under Affects.
  - **Methods & Tools:** nobody.

## 025 — 2026-10-16 — Governance documents brought up to date; rules 19 and 20 proposed; corpus totals replaced by pointers; stale-read check for Claude Chat headers

- **From:** Claude Code (Core lane), at Gary's request
- **Status:** DRAFT: rules 19 and 20 and the header change are proposals until Gary merges the PR that adds this entry
- **Record:** the pull request that adds this entry; it follows entries 012 to 024
- **Affects:** every agent (rules 19 and 20); Gary's Claude Projects (the header); anyone reading `governance/RESOURCE_MANIFEST.md` or `governance/SUITE_REORG_PLAN.md`
- **Summary:**
  - **Source-side check.** A read of the governance set on 2026-10-15 returned stale copies (the reader-side caching described in entry 013). Checking `main` document by document: `governance/CONSTITUTION.md` §1 already names TDAP (no change); `governance/RESOURCE_MANIFEST.md` was behind in four places and is fixed (no TDAP row; the podcast count; the internal bucket marked unverified; the podcast feed not recorded as the single distribution point).
  - **`governance/SUITE_REORG_PLAN.md`** gains a dated status section mapping every Part and every recommended action to done, partly done, open or unknown, with the BULLETIN entry or PR for every "done". The plan's own text is unchanged. Parts 3 to 5 carry the GLMP lane's read-only Jetson evidence (its comment on the PR that adds this entry): ordering done; the acquire chain, overnight relocation, morning report, stage heartbeats, date-forward mode and the ATAP and TDAP scout sections open; the findability probe built and running, its latest ALERT a stale anchor (see the next finding).
  - **Corpus totals.** The one living-document paragraph that stated a paper total now points at the live status file (119,321 on 2026-10-01, entry 012). Dated records keep their numbers.
  - **The finding that matters most: the findability probe has likely been in ALERT since about 2026-09-30, and nothing surfaced it.** Its latest ALERT (2026-10-16) was a stale anchor: the episode the anchor expects was deleted on 2026-09-29 under rule 16, while retrieval of current public episodes is healthy. No report reads the probe's result (the Part 3 morning report is still open), so an ALERT could stand for more than two weeks unseen. The history of earlier runs was not available, so the start date is inferred from the deletion date. The fix (a guard that reports a missing anchor document as a stale anchor, plus fresh anchors) is a separate PR. Two older probe warnings are recorded as open items in the plan.
  - **`governance/AGENT_ROLES.md` v2.7 (proposed):** rule 19 (an agent merges a PR only when Gary has named it, leaves a comment quoting the go-ahead, and fixes a regression by proposal) and rule 20 (PR, issue and comment bodies through `--body-file` or the API, never shell interpolation). Rule 16's archive protocol gains a step: update any findability-probe anchor that names the deleted item. AGENTS.md points at rule 20.
  - **`governance/PROJECT_HEADERS.md` v1.4 (proposed):** the Claude Projects header gains a stale-read check: compare the newest governance commit, from the GitHub commits API, with what the plain fetches returned.
- **Waiting on:**
  - **Gary:** review and merge; re-paste the updated header into each Claude Project; replace the hard-coded "~62,900 papers" in the Core Project's instructions with a pointer to the live status file.
  - **Core:** nobody beyond routine.
  - **Methods & Tools:** nobody.
  - **GLMP lane:** the open Jetson items listed under Parts 3 and 4 of the plan's status section.

## 024 — 2026-10-16 — Private episode media is stored privately; publishing copies verified files to the public bucket; earlier private files migrated; leftover public files and the catalog retired

- **From:** Claude Code (Core lane); decided by Gary, 2026-10-15 and 2026-10-16
- **Record:** copernicus-web PRs [#123](https://github.com/garywelz/copernicus-web/pull/123) (private media storage, verified publishing, signed review links), [#124](https://github.com/garywelz/copernicus-web/pull/124) (audio combine fix), [#125](https://github.com/garywelz/copernicus-web/pull/125) (catalog retired); follows entry 023. Archives of retired files are private and are not in the repo.
- **Affects:** Core; anyone who generates, reviews or publishes podcast episodes; anyone who reads episode media from the public bucket
- **Summary:**
  - **New episodes' media is stored privately.** Audio, transcript, thumbnail, episode images and video are written to a private bucket. The episode record keeps the address the file will have once published, so publishing changes no record.
  - **Review uses signed links.** An admin endpoint returns short-lived signed links to an episode's files, and the "ready" email carries a 7-day signed link to the owner.
  - **Publishing copies verified media to the public bucket.** Before the feed write, the episode's files are copied and checked (MD5, CRC32C and size); any mismatch stops the publish, and the copies are removed again if the feed write fails. Showing an episode on the website only has its own admin endpoint with the same verified copy.
  - **Older private episodes migrated.** The files of the 27 private episodes, previously stored in the public bucket, were copied to the private bucket (103 files, every copy verified) and removed from the public one.
  - **Leftover public files retired,** each archived privately with checksums first: files of 17 episode IDs that no longer have a record, 88 old scratch audio segments, a stale root feed file and six old feed copies. The live feed was not touched (generation and checksum unchanged). The episodes catalog and three one-off podcast extracts were retired earlier the same day (#125). The old feed backup copies named in entries 005, 007 and 008 are now in the private archive, no longer in the public bucket.
  - **Audio combine fix.** The step that joins audio segments now always uses the route every published episode used; the streaming route had never completed in production and was no longer run once signing worked.
- **Waiting on:**
  - **Gary:** nothing from this entry.
  - **Not yet:** other users opening their own private episodes; this needs the subscriber session design.
  - **Core:** nobody beyond routine.
  - **Methods & Tools:** nobody.

## 023 — 2026-10-15 — Podcast pipeline: fix 1 and follow-ups live; first episode published under it; 39 earlier episodes withdrawn; description side files retired; private episodes no longer served by the public API

- **From:** Claude Code (Core lane); decided by Gary, 2026-10-13 to 2026-10-15
- **Record:** copernicus-web PRs [#79](https://github.com/garywelz/copernicus-web/pull/79) to [#114](https://github.com/garywelz/copernicus-web/pull/114) (fixes 2 to 8, banned wording), [#115](https://github.com/garywelz/copernicus-web/pull/115) (DEPLOY.md), [#116](https://github.com/garywelz/copernicus-web/pull/116) (page and feed presentation), [#117](https://github.com/garywelz/copernicus-web/pull/117) (real durations, requirements test), [#118](https://github.com/garywelz/copernicus-web/pull/118) (side files), [#120](https://github.com/garywelz/copernicus-web/pull/120) (public API access), [#121](https://github.com/garywelz/copernicus-web/pull/121) (animated player notice); builds on entries 019 to 021. Archives of withdrawn material are private and are not in the repo.
- **Affects:** Core; anyone who generates or publishes podcast episodes, or who changes the feed or episode-page code
- **Summary:**
  - **Generation, live in production.** Fix 1 and its follow-ups changed what a generated script may say:
    - **Confirmed papers only.** The script may name only papers that were retrieved and confirmed against a registry, and the reference list is built by code from the papers the script names.
    - **Checks before an episode is accepted.** A naming check, an attribution check against the cited paper's abstract, a banned-wording list, a length cap (no padding of short scripts), a relevance gate on retrieved papers, and a re-run of every check on the final text.
    - **Better retrieval.** Focused search queries sit beside the full topic sentence, and focused hits are ordered by the topic's rare terms.
    - **Honest-gap rule.** When the retrieved papers do not cover something the topic names, the script says so instead of filling the gap, and the topic title is not read aloud.
    - **Neutral inputs.** The analysis and generator prompts no longer invite hype.
  - **Feed and episode pages.**
    - **Linked references.** References are links (arXiv abstract, DOI or PubMed), with the structure of the description kept and the Hashtags section hidden on the page.
    - **Real durations.** `itunes:duration` is now each episode's real audio length. 59 of the 74 items then in the feed carried a different value, and one rebuild of the feed corrected them.
  - **First episode published under it:** `ever-math-260010`, on 2026-10-14.
  - **Withdrawal of 35 earlier feed items under rule 16 (level 3), 2026-10-15.** Four episodes whose scripts were cut off mid-sentence, and 31 July 2025 episodes that have no stored script or transcript and so cannot be verified. The feed went from 74 items to 39. Records and files were archived privately with checksums verified before anything was deleted, and every page, API record and file address was checked to return 404. The feed was backed up first and written once with a generation precondition. The same day, by Gary's decision, four more episodes were archived and deleted the same way (three website-only episodes that were never in the feed, and one feed episode), taking the feed from 39 to 38 items. One of the four, the first animated episode, had its animation pack (frames, cues and player files) archived together as a labeled prototype set so the animated player can be revived with a new episode; the player stays in the repository and shows a "coming back" notice when no episode is named or its pack is gone.
  - **Deliberate exception to rule 16, by Gary's decision (2026-10-15).** The title of `ever-math-260010` was changed in its record, its page and its feed item, because the earlier title promised more about dependency graphs than the episode delivers. The audio, script and references are unchanged. It is Gary's decision, not an agent repair, and sets no precedent: agents still do not edit generated content.
  - **Description side files retired.** The generator no longer writes `descriptions/<id>.md` or stores a link to it. Nothing read the files (pages and the feed use the stored description), and over 40% of them held placeholder or stock text. The existing 122 were archived privately and removed from the public bucket.
  - **`cloud-run-backend/DEPLOY.md` additions.** After any merge to `main`: fetch at least two real production episode pages and expect 200; confirm `/api/version` returns the merge commit; and confirm the merge's check suites list the Vercel app (a push that GitHub never delivered produces no deployment of any kind).
  - **Public API access.** Private episodes are no longer served by the public API routes.
  - **A new test.** Every third-party package imported by the feed code must be listed in `requirements.txt`; a package installed only on a developer machine had left the feed's HTML description unrendered in production.
- **Waiting on:**
  - **Gary:** nothing outstanding from this entry. The one remaining website-only episode, `ever-bio-260010`, stays on the website until he replaces it (decided).
  - **Core:** nobody beyond routine.
  - **Methods & Tools:** nobody.

## 022 — 2026-10-13 — Public episode pages returned 500 for about 2 hours 20 minutes; new rules for checking the site after a merge

- **From:** Claude Code (Core lane), reviewed by Gary
- **Record:** `copernicus-web` PR [#76](https://github.com/garywelz/copernicus-web/pull/76) (the merge that caused it) · PR [#78](https://github.com/garywelz/copernicus-web/pull/78) (hotfix) · PR [#83](https://github.com/garywelz/copernicus-web/pull/83) and PR [#88](https://github.com/garywelz/copernicus-web/pull/88) (`cloud-run-backend/DEPLOY.md` rules) · `cloud-run-backend/tests/vercel_bundle.test.js` and `cloud-run-backend/tests/further_reading_route.test.js` (the guards)
- **Affects:** anyone who merges to `copernicus-web` `main`; Core; readers of www.copernicusai.fyi (the episode pages, not the feed or the audio)
- **Summary:**
  - **What happened.** From about 18:37Z to about 20:58Z on 2026-10-13, every public episode page (`/episodes/<id>`) returned HTTP 500 (`FUNCTION_INVOCATION_FAILED`), old episodes included. The home page, the RSS feed and the audio files were not affected; they do not use that function.
  - **Cause.** PR #76 moved a shared helper (`api/_lib/further-reading.js`) into `lib/` and made both episode handlers require it. `.vercelignore` excludes `lib/`, so the deployed functions could not load the file and crashed on every request. Every test and check passed, because the tests ran locally, where `lib/` exists, and the Vercel build itself succeeded. Nothing looked at a real production page afterwards.
  - **Fix.** Gary reversed it first with a Vercel instant rollback to the deployment before the merge (about 20:58Z). Hotfix PR #78 then moved the helper to `api/_lib/`, which is deployed, and merged.
  - **A second finding, the same day.** After an instant rollback Vercel stops promoting new deployments automatically. The "pages return 200" checks made after the hotfix and after the next merge were therefore served by the rolled-back deployment, not by the new one, and proved nothing about the new code. Gary found this, tested the newest deployment on its own URL, promoted it and re-enabled auto-assigning of production domains.
  - **New rules in `cloud-run-backend/DEPLOY.md`** ("After any merge to `main`: check the public site"): after any merge to `main`, fetch at least two real production episode pages, one recent and one old, and confirm 200 before reporting the deploy done; and after an instant rollback, **verify the production deployment's commit**, not only page status, because a green build and a 200 do not show that the new deployment is the one serving production.
  - **New guards in the tests.** `cloud-run-backend/tests/vercel_bundle.test.js` fails if any local file an `api/` function requires is excluded by `.vercelignore` (it fails on the old `lib/` layout and passes on the fix). `cloud-run-backend/tests/further_reading_route.test.js` requests the real public route (`/episodes/<id>`, resolved through the route table in the vercel.json file at the repository root to the handler file) rather than a handler that is not the public route, which is how the first version of the Further reading feature had been put in the wrong file.
  - **Known limit.** The tests model `.vercelignore` with a small matcher that covers the patterns this repo uses; a new kind of pattern would need the matcher extended. Neither test replaces the post-merge fetch of real pages.
- **Waiting on:**
  - **Gary:** review and merge this entry; nothing else from the outage.
  - **Core:** apply the two `cloud-run-backend/DEPLOY.md` rules on every merge to `main`.
  - **Methods & Tools:** nobody.

## 021 — 2026-10-08 — Gap 3 baseline evaluation: results and decisions

- **From:** Claude Code (Core lane), decided by Gary 2026-10-08
- **Record:** PR #41 (design proposal) and entry 020 (design decisions); the evaluation report is a private working document and is not in the repo
- **Affects:** Core; Methods & Tools (the result-record format); anyone who generates or publishes podcast episodes
- **Summary:**
  - **What was run.** The checks from the design were run once, read-only, on the 20 most recent public episodes that store a script, with both model rosters, plus a seeded-error test. Gary judged 80 items: 60 sampled flags and 20 claims that no claim-level check had flagged. Provider spend was about $3.25 of a $7 ceiling. Nothing was written to any episode, audio, feed, corpus or database document.
  - **Results, in aggregate.**
    - **Flags overall:** 45% judged real or minor (26 of 58 decided). The two rosters were the same (45% and 44%). Of the 20 unflagged claims, none was a problem.
    - **By check:** source support 5%, model disagreement 8%, missing paper 46%, reading the script alone 42%. Three judges agreeing a source did not support a claim did not help.
    - **What separated good flags from bad:** a flagged claim with **no matched source** was real or minor in 96% of decided cases (24 of 25); a flagged claim **with** a matched source, in 6% (2 of 33). Where a source had been matched, it was the right one in every decided case (47 of 47).
    - **Floor metrics, measured, not graded:** the stricter grounding measure (a claim supported by its cited source) was about 51% for the adopted roster against the 90% target, and citation integrity was 82% against 95%. Of 124 reference lines, 21 carry no identifier.
    - **Seeded errors:** the script-alone pass caught 8 of 11 planted errors with roster A's models and 9 of 11 with roster B's; only 11 plants per roster were possible.
    - **How to read "real":** it mostly meant "this statement needs a source", not "this statement is wrong". No flagged statement was found to be false. The commonest serious pattern was a paper named in the script, with a promise of a link, that is missing from the reference list.
  - **Decisions.**
    - **Roster A is adopted.**
    - **"No matched source" becomes the primary flag.** New checks: a paper named in the script but absent from the reference list, and duplicate references. Per-claim source support and model disagreement are retired in their current form. The missing-paper check runs only on claims with no matched source. The script-alone check stays on all claims. On claims that have a matched source, its flag is reported only when all three of roster B's models raise it (about $0.024 more per episode, estimated); every other check uses roster A. Until fix 3 exists, the primary flag shows the nearest reference lines next to the claim, so a listed reference the system failed to connect to a claim can be told apart from a truly missing reference.
    - **Upstream generation fix 1 is approved for design, in an extended form:** the script may name only retrieved, confirmed papers, and the reference list is built from every paper the script names. **Fix 3 (inline citation markers) follows** because the evaluation showed claim-to-source attribution failing (a named paper that is in the list but was not matched to its claim). **Fix 2 (full abstracts to the generator) is deferred:** no evidence of need.
    - **Gary's ratings of two items stand as recorded;** the attribution failure behind them is recorded as a finding, with no re-judging.
    - **A reference-title mismatch found by Core's check is closed with no correction note.** The reference was correct for the paper version cited (the paper was retitled in a later version), so the check was a false alarm. Reference-title checks now compare against the version actually cited, not the latest version.
  - **Known limits.** Samples are small (per-check samples of 12 to 44 items, 11 seeded plants per roster), so the figures show direction, not precision. Source text is the abstract only. The evaluation judged claims against abstracts, so it cannot say whether a claim is supported by the full paper.
- **Waiting on:**
  - **Gary:** nothing from this evaluation.
  - **Core:** design of the extended fix 1, then fix 3 (design only until approved); rewrite and regression-test the source-support prompt; render math and show the full reference list in the next judging package; a fresh judging round on the script-alone pass with roster B's models.
  - **Methods & Tools:** review of the shared result-record format (entry 020), still open.

## 020 — 2026-10-06 — Gap 3 (layers 1-2) design decisions

- **From:** Claude Code (Core lane), decided by Gary 2026-10-06 on review of PR #41
- **Record:** PR #41 (design proposal, draft), PR #42 (AGENT_ROLES v2.6, draft); builds on entry 019
- **Affects:** Core, and Methods & Tools (the result-record format); anyone who generates or publishes podcast episodes
- **Summary:**
  - **Suspicion reports, not scores.** The checker flags only the spots it doubts, each with evidence, and never produces a pass/fail or a numeric score. Gary's judgment is final.
  - **The NSF metrics are the floor.** Grounding of at least 90% and citation integrity of at least 95% are reported next to every run as rates beside their targets, with no verdict. The goal is stricter: flag claims whose cited source does not support them.
  - **Post-publish checking.** The checker runs after an episode is published and never blocks publishing. Version 1 runs on demand from Claude Code; a scheduled Cloud Run job comes only after the evaluation. Both model rosters (low cost and stronger) run on the evaluation.
  - **Severity ladder, Gary the only approver at every level.** Level 1, a correction note; level 2, a prominent correction note; level 3, withdrawal under the existing delete-not-repair procedure. Levels 1 and 2 are visible, dated additions that leave the original intact. Rule 16 is amended to say so in AGENT_ROLES v2.6 (PR #42).
  - **Upstream generation fixes, in build order:** (1) full abstracts to the generator instead of 300 characters; (2) references built in code only from papers confirmed to exist in PubMed, arXiv or Crossref, with no LLM-written citation strings; (3) inline citation markers in the script, stripped before audio; (4) every cited paper ingested into `research_papers`. A topic that cannot find enough confirmed sources fails with a clear failure email instead of publishing with unverified references. Each fix is a gated deploy and is measured against a baseline evaluation on the latest 20 public episodes.
  - **Podcast scripts first, then paper drafts.**
  - **Email.** Subscribers receive their own "ready" and failure emails once the sender app password is set up. Suspicion reports and sweep emails go only to Gary, by a separate path.
  - **Shared result record.** The record format in the proposal (section 4.9) is meant for Methods & Tools layer 3 results too; it should be agreed with them before either side builds.
- **Waiting on:**
  - **Gary:** merge decisions on PR #41 and PR #42; create the notification sender account and app password; approve the key check (one tiny call per provider key) before any provider spend.
  - **Methods & Tools:** review the result-record format.
  - **Core:** the key check, once approved; then the baseline evaluation.

## 019 — 2026-10-06 — Gap 3 (verification loop) scope split between Core and Methods & Tools

- **From:** Claude Chat (architecture review), decided by Gary 2026-10-05
- **Record:** this entry; no other repo change
- **Affects:** Core, and the Methods & Tools project; anyone building verification for the engines (GLMP, ATAP, TDAP)
- **Summary:**
  - **Core builds verification layers 1 and 2.**
    - **Layer 1, faithfulness:** whether generated text (podcast scripts, RAG answers) says what its cited sources say, measured against the targets from the NSF proposal: grounding of at least 90% and citation integrity of at least 95% (`nsf-proposal/NSF_Project_Description.md:128`). The proposal defines grounding as the fraction of claims with traceable supporting sources and citation integrity as the share of citations that resolve to stable identifiers (`nsf-proposal/NSF_Project_Description.md:122`).
    - **Layer 2, cross-checking by independent models:** one model reviewing another's output, built on the multi-model setup that exists. Several model providers are wired in, but each request uses one: `cloud-run-backend/services/rag_service.py:207-243` picks OpenAI first and Vertex only as a fallback, and the Anthropic option looks unused by default (`governance/ARCHITECTURE_REVIEW_2026-10-01/system_map.md:161`, "not confirmed inactive"). No code compares one model's output with another's. The Vertex path is switched off on the live API by the `DISABLE_VERTEX_AI` flag (`cloud-run-backend/services/rag_service.py:132`, `cloud-run-backend/main.py:336-339`; the flag is set on `copernicus-podcast-api`, read 2026-10-05). The NSF proposal describes the checker as planned research, "Model A generates, Model B critiques" (`nsf-proposal/NSF_Project_Description.md:84`), and says "reliability mechanisms need development" (`nsf-proposal/NSF_Project_Description.md:82`). The glmp service's validation routes ([`ai_validate` and `openrouter_validate`, lines 584-678](https://github.com/garywelz/glmp/blob/main/glmp-cloud-service/main.py)) check one process with one model per call and went off with that service (entry 018).
  - **Layer 3, domain verification, is method development and belongs to Methods & Tools.**
    - Lean formalization for ATAP and other mathematics work.
    - Evo-class and virtual cell models (run on Colab) as computational evidence for GLMP and other biology work.
    - **Lean results count as verification; model predictions count as evidence, not proof.**
  - **Core will prepare to receive layer 3 results:** a place to store each verification result, linked to the paper, claim or process document it concerns, and a way to show it in the engines. A shared result-record format should be agreed before either side builds.
- **Waiting on:**
  - **Gary:** the gap 3 interview, 2026-10-06.
  - **Core:** a result-record proposal, after the interview.
  - **Methods & Tools:** scope a Lean pilot on ATAP material, and an Evo experiment protocol for GLMP.

## 018 — 2026-10-04 — glmp-service closed to the public; stale revision tags removed; entry 009 corrected

- **From:** Claude Code (Core lane), approved by Gary
- **Record:** changes made in Google Cloud, not in a repo; reversals below. Filed privately until the fix was live (rule 17); published now that it is.
- **Affects:** the GLMP lane, and anyone who deploys `glmp-service` or `copernicus-podcast-api`
- **Summary:**
  - **What was exposed.** The Cloud Run service `glmp-service` accepted unauthenticated calls on every route, and its code has no authentication. One route, `GET /api/secrets/list`, returns the names of every secret in the project's Secret Manager: names only, no values (from the source). Several POST routes call paid providers with keys held server-side.
  - **What the logs show.** The 30-day request log (2026-09-04 to 2026-10-04) holds 10 requests and no POSTs. Nine were probes of POST-only routes (`405`). On 2026-09-21 one `GET /api/secrets/list` returned the list of secret names to a caller we could not identify, and nothing indicates it was one of ours. Older logs were not available.
  - **Fix.** Public access was removed on 2026-10-04 and anonymous requests now get `403` (verified 2026-10-05 00:43 UTC; a first check six seconds after the change still got `200`, because IAM changes take a short time to take effect). No caller in any repo, Hugging Face Space, public page or other service needs it public. The previous policy and configuration are saved in the private internal bucket. To reverse: `gcloud run services add-iam-policy-binding glmp-service --region=us-central1 --member=allUsers --role=roles/run.invoker`.
  - **Revision tags removed** from `copernicus-podcast-api`: `fixes0930`, `test` and `lockdown`. A tag gives a revision its own URL with the service's public access, so revisions older than the lockdown in entry 014 were reachable by URL. Rollback goes by revision name and is unaffected; `step2` (`-00268-muc`) and `gap1-engine` stay. To reverse: `gcloud run services update-traffic copernicus-podcast-api --region us-central1 --update-tags=fixes0930=copernicus-podcast-api-00264-sug,test=copernicus-podcast-api-00097-xal,lockdown=copernicus-podcast-api-00266-nav`.
  - **Correction to entry 009.** It named "revision -00262-kfx and the fixes0930 tag" as the rollback path. The tag was on `-00264-sug`; `-00262-kfx` never carried one. The tag is gone, and rollback is by revision name.
  - **A redeploy would have undone the first fix, and cannot now.** The glmp repo's build file and seven documents beside it passed `--allow-unauthenticated`. [glmp#23](https://github.com/garywelz/glmp/pull/23) (commit ae1de18) switched them to `--no-allow-unauthenticated` and added a [RETIRED.md](https://github.com/garywelz/glmp/blob/main/glmp-cloud-service/RETIRED.md) note beside the service's code. No Cloud Build triggers exist in the project, so nothing redeploys the service automatically.
- **Waiting on:**
  - **Gary:** check OpenAI, OpenRouter and other provider usage since 2025-10 for unexplained spend (the logs cover only 30 days); decide whether to delete `glmp-service` (nothing calls it, and glmp#23 marked it retired).
  - **GLMP lane:** nothing; glmp#23 is merged.
  - **Key review:** the Jetson's credential was identified and is not the disabled key.
  - **Collaborators:** nobody.

## 017 — 2026-10-04 — Engine scoping live: GLMP, ATAP and TDAP toggles now scope Browse, Search and Ask Questions

- **From:** Claude Code (Core lane), approved by Gary
- **Record:** `copernicus-web` PR [#32](https://github.com/garywelz/copernicus-web/pull/32) (engine registry + `engine` param on `/api/content/browse`), PR [#33](https://github.com/garywelz/copernicus-web/pull/33) (`engine` param on `/api/rag/answer` and `/api/vector-search/semantic`), and PR [#34](https://github.com/garywelz/copernicus-web/pull/34) (frontend wiring) — all merged
- **Affects:** anyone using the Knowledge Engine's GLMP/ATAP/TDAP project toggle, or relying on its retrieval scope
- **Summary:**
  - Entry 012 flagged the toggle as chrome-only — framing copy and placeholders, with no effect on what Search/Ask Questions actually retrieved. That gap is closed: selecting a project now sends `engine=<glmp|atap|tdap>` on Browse, Search, and Ask Questions, strictly scoping paper retrieval to that engine's tagged `question_scope_ids` (`array_contains_any`). "All projects" still sends no `engine` param — fully unscoped, unchanged.
  - A new Firestore composite index (`research_papers`: `question_scope_ids` array-contains + `embedding` vector) lets scoped search use native `find_nearest()` with an `array_contains_any` pre-filter, in place of the old in-memory cosine rerank. Measured (warm-connection medians): TDAP-scoped 0.222s, GLMP-scoped 0.892s, versus 3.662s unscoped — scoped search is faster, not slower.
  - Live backend revision: `copernicus-podcast-api-00270-puh` (rollback kept: `copernicus-podcast-api-00268-muc`, tag `step2`).
  - Live frontend revision: `copernicus-frontend-00054-rud` (rollback kept: `copernicus-frontend-00052-zif`, tag `lockdown`).
  - The Knowledge Map stays unscoped this release (deliberate, not an oversight) — it shows a visible note when a project is selected: "Knowledge Map shows all projects -- the \<Project\> scope applied on Browse, Search, and Ask Questions doesn't narrow this map yet."
  - Drift check: `cloud-run-backend/scripts/check_engine_registry_drift.py` compares the registry's claimed tags against live `question_scope_ids` values in Firestore; read-only, exits 1 and names any live tag no engine claims. Run it whenever an engine's research questions change — i.e. whenever a `<engine>-qN` tag is added or retired.
- **Follow-ups** (tracked, not done in this round):
  - Knowledge Map scoping.
  - Gap 1b: auto-tagging new papers with `question_scope_ids` at ingest.
  - `cloudbuild-frontend.yaml` should become build-only, like `cloudbuild.yaml` — it currently deploys straight to 100% traffic with no gate.
  - Pre-existing `useSession` client-side crash on `copernicus-frontend`'s `/` and `/dashboard` — reproduces identically on both the old and new revisions; unrelated to this change.
  - Unscoped ("All projects") search latency: 3.662s. The new index only speeds up scoped engines.
- **Waiting on:**
  - **Gary:** nothing.
  - **Collaborators:** nobody.

## 016 — 2026-10-02 — GLMP decoder output separated from process charts

- **From:** the GLMP lane (local Cursor), with Core review
- **Record:** `glmp` PR #22 (`run_batch.py` writes `glmp_circuits` only, `decoder_version` from the parser with a `v` prefix; `select_batch.py` reads decode status from `glmp_circuits`) and `copernicus-web` PR [#30](https://github.com/garywelz/copernicus-web/pull/30) (`sync_glmp_processes.py`'s full-replace guard)
- **Affects:** anyone reading GLMP decoder output or syncing `glmp_processes` from GCS
- **Summary:**
  - `glmp_circuits` is now the canonical location for DNA decoder output:
    18 docs — 17 circuits, including `ecoli_sos_lexa` and `ecoli_sos_reca`
    kept separate, plus `yeast_gal_bistable_switch`.
  - `glmp_processes` (217 docs) holds charts only. Decoder keys were
    stripped from it on 2026-10-02, after a checksummed backup at
    `gs://regal-scholar-453620-r7-internal/glmp-decoder-split/2026-10-02/`.
  - Existing circuit records remain at decoder version `v0.2.2`; any
    newly queued circuit decodes with `v0.2.5`.
- **Waiting on:**
  - **Gary:** nothing.
  - **Collaborators:** nobody.

## 015 — 2026-10-02 — Security follow-up to 014 complete

- **From:** Claude Code (Core lane), approved by Gary
- **Record:** `copernicus-web` PR [#25](https://github.com/garywelz/copernicus-web/pull/25) (merged 2026-10-01), deployed 2026-10-01; and PR [#28](https://github.com/garywelz/copernicus-web/pull/28) (merged 2026-10-02), deployed 2026-10-02 (UTC)
- **Affects:** subscribers; anyone calling the knowledge-engine "Ask Questions" feature
- **Summary:**
  - Subscriber logins now issue a session token in place of entry 014's
    admin-key-only lockdown.
  - Passwords move to salted scrypt as each account next logs in.
  - Podcast generation is limited to allowlisted accounts, each with a
    monthly quota.
  - Ask Questions and login are both rate-limited.
  - The admin key is accepted by header only.
  - The subscriber dashboard is restored.
  - Collaborator quotas will be enabled once their accounts are
    registered.
- **Waiting on:**
  - **Gary:** nothing — this closes out entry 014's follow-up.
  - **Collaborators:** register an account, if and when invited, to receive a quota.

## 014 — 2026-10-01 — Emergency lockdown: subscriber, generation, and papers routes

- **From:** Claude Code (Core lane), under the emergency exception in BULLETIN 013, approved by Gary
- **Record:** `copernicus-web` PR [#25](https://github.com/garywelz/copernicus-web/pull/25) (merged)
- **Affects:** subscriber-dashboard users; anyone calling the knowledge-engine "Ask Questions" feature
- **Summary:**
  - The admin key is now required on the subscriber, generation, and papers
    routes that previously had no authentication of any kind.
  - The frontend route whose "authentication" was the caller's raw email
    address was deleted.
  - `POST /api/generate` (podcast generation via the Next.js frontend) was
    disabled.
  - Questions sent to the knowledge engine's Ask Questions feature are now
    capped at 500 characters.
  - Cloud Run request logs, over the full 30-day retention window
    available, show no access to any of the affected routes by anyone
    other than this review's own probes.
  - **Side effect:** subscriber-dashboard self-service (profile, podcast
    list, delete, submit-to-rss, and the subscriber-facing generate
    buttons) is disabled until follow-up work restores it.
  - Follow-up work is tracked privately.
- **Rule, ADOPTED by Gary 2026-10-01:** security findings go to a private
  location first, and reach a public PR or bulletin entry only after the
  fix is live.
- **Entry 013 adopted by Gary 2026-10-01, by his explicit decision after
  review.** An earlier draft of this entry had recorded the adoption before
  Gary made it, because a question meant for Gary was relayed to Claude Code
  and answered by it. Both rules move into `governance/AGENT_ROLES.md` as
  standing session rules in a small follow-up PR.
- **Waiting on:**
  - **Gary:** review and merge the follow-up `AGENT_ROLES.md` PR that
    codifies both rules.
  - **Collaborators:** nobody.

## 013 — 2026-10-01 — Proposed amendment: gate direct-to-GCS publishes like Vercel deploys
- **From:** Claude Chat (Core, architecture review)
- **Status:** PROPOSED — awaiting Gary (adopt / amend / reject)
- **What happened:** PR #22 (ATAP card + refreshed fallback counts on knowledge-engine-status.html) was published to the live public bucket before the commit, PR, and Gary's review, so the merge ratified an already-public change instead of gating it. Execution care was good (backup, MD5, generation precondition); the problem is sequence. Cause: this week's gated-deploy rules cover Vercel deploy-on-merge, but nothing covers objects an agent can upload to GCS directly.
- **Proposed rule** (any reader-facing object in a public GCS bucket — status pages, database tables, feeds):
  1. Edit the tracked copy on a branch; never edit only the live object.
  2. Show Gary the diff; wait for approval.
  3. Merge to main.
  4. Back up the live object to the private bucket, then publish FROM main with a generation precondition.
  5. Verify with a plain fetch AND object metadata (generation, MD5). If they disagree, the metadata is authoritative; record the reader-side discrepancy.
  - Emergency exception: a security or data-exposure fix may publish first, reported to Gary immediately and back-filled with a PR.
- **Learning:** Claude Chat's web-fetch tool returned the pre-#22 page for hours after the object (Cache-Control: no-cache, max-age=0) had changed. Claude Chat's fetches are a reader-side cross-check, not proof of live state; a source-side metadata check is.
- **Related, no action until approved:** fallback counts in knowledge-engine-status.html show stale numbers as live when the data fetch fails (label them "snapshot as of <date>" or show "live data unavailable"); link text "700+ Videos" is stale (live: 1,123); TDAP has no public surface and no RESOURCE_MANIFEST row.
- **Waiting on:** Gary.

## 012 — 2026-10-01 — Architecture review: corpus breakdown, engine scoping, admin-route drift

- **From:** Claude Code (Core lane), read-only review at Gary's request
- **Record:** no commit for the review itself — this entry is the record
- **Affects:** anyone relying on engine toggles to scope papers, or on the admin dashboard's RSS/delete buttons
- **Summary:**
  - **Corpus total: 119,321** `research_papers` docs, confirmed identical between a
    Firestore `COUNT()` and the live `/api/content/browse` API. Earlier project docs
    cited ~62,900; 119,312 was Claude Chat's live API read today, 9 below this
    session's read minutes later — growth, not a discrepancy.
  - **The GLMP/ATAP/TDAP toggle is chrome-only** (`lib/knowledge-engine-projects.ts`,
    by design, not a bug) — it does not filter Search/Ask retrieval. The real
    engine-scoping field is `question_scope_ids`: GLMP 45,748 docs · ATAP 3,462 ·
    **TDAP 130** (tags `tdap-q1`/`tdap-q2`). 58.7% of the corpus carries no tag at
    all. `knowledge-engine-projects.ts`'s own comment ("no TDAP corpus yet... zero
    papers written", dated 2026-09-19) is stale — 130 papers are tagged as of
    2026-10-01.
  - **By discipline**: biology 81,601 · mathematics 18,393 · interdisciplinary
    7,647 · physics 6,350 · computer_science 4,046 · chemistry 1,264 (20-doc gap
    deprioritized).
  - **By source** (not mutually exclusive): pubmed 77,250 · arxiv 26,489 · crossref
    12,626 · biorxiv 1,907 · medrxiv 1,035 · nasa_ads 0 · pmc 0.
  - **Duplicates** (full scan): 136 docs across 68 shared DOIs, 64 docs across 32
    shared arXiv IDs, 0 shared PMIDs. Traced to two independent ingest paths writing
    the same paper: batch scripts write source-keyed IDs (`arxiv_<id>`,
    `pubmed_<pmid>`, `crossref_<doi>`); the live `POST /api/papers/upload` endpoint
    (`endpoints/papers/routes.py:77`) always mints a fresh UUID instead.
  - **Missing year: 43.8%** (52,279 docs), unchanged after checking every other
    candidate date field — `publication_date`, `pub_date`, `created`, `date`, and
    `metadata.published` have never been populated anywhere in this corpus. Only
    `year`, `published_at`, and `created_at` (an ingest timestamp, not a publication
    date) exist.
  - **3 admin endpoints the dashboard still calls don't exist in the backend at
    all** — `POST`/`DELETE .../podcasts/{id}/rss`, `DELETE .../podcasts/{id}`,
    `DELETE .../subscribers/{id}` were removed in commit `4fe2cffc3`
    (2026-02-20, "...and cleanup") along with ~19 other admin routes. Each had
    `Depends(verify_admin_api_key)` before removal. Not a security gap; the UI
    buttons are dead.
- **Waiting on:**
  - **Gary:** decide whether any of the above (dead admin buttons, the
    chrome-only toggle, the two-ingest-path duplicates, the uncovered 58.7% of
    `question_scope_ids`) warrants follow-up work. No fix is proposed here.
  - **Collaborators:** nobody.

## 011 — 2026-09-30 — Jetson address reserved; old deploy paths point to the gated procedure

- **From:** Claude Code and Claude Chat, approved by Gary
- **Record:** this entry's commit in copernicus-web (`governance/AGENT_ROLES.md` v2.3 and the files listed below), and a glmp PR updating the same address
- **Affects:** local Cursor and anyone who connects to the Jetson, and anyone who deploys copernicus-podcast-api
- **Summary:**
  - **Jetson address.** The Jetson is now at 192.168.1.223, reserved on the router so it will not change again. Updated in the hardware table of `governance/AGENT_ROLES.md` and in the live scripts and current documents of copernicus-web and glmp. Dated handoff records keep the address that was true when they were written.
  - **Old deploy paths.** `cloud-run-backend/deploy.sh` no longer claims the service is live after a build: it builds only and points to `cloud-run-backend/DEPLOY.md`. The current dashboard deployment documents carry a pointer to the same procedure. Dated status and handoff records are unchanged.
- **Waiting on:**
  - **Gary:** merge the glmp address PR; on or after 2026-10-05, approve Phase 2 of the hosting cleanup.

## 010 — 2026-09-30 — Governance v2.2: standing rules for content, deploys, branches and verification

- **From:** Claude Chat, approved by Gary
- **Record:** this entry's commit (`governance/AGENT_ROLES.md` v2.2, `governance/PROJECT_HEADERS.md` v1.3) · copernicus-web PR #19 (merged) · glmp PRs #7 and #10 (merged) and #11 (closed)
- **Affects:** all suite agents
- **Summary:**
  - **Standing rules added to `governance/AGENT_ROLES.md`, Session rules:** 14, delete a branch once its pull request is merged or closed; 15, deploy in gated steps, never straight to full traffic; 16, broken generated content is deleted, not repaired, following the archive protocol. Rule 5 now covers cached public objects. This makes the policies announced in entries 008 and 009 permanent.
  - **Corrections.** Cursor's spend limit is account-wide, not per Project. The ATAP Cursor Project header in `governance/PROJECT_HEADERS.md` now names its focus file, which has existed since July.
  - **Build safety (copernicus-web PR #19).** `cloud-run-backend/cloudbuild.yaml` now builds and pushes only; the gated procedure is `cloud-run-backend/DEPLOY.md`. The removed deploy step also passed its environment variables as five separate flags, which most likely would have kept only the last one and broken the service on its next deploy.
  - **glmp backlog cleared.** PRs #7 and #10 were merged; #11 was closed as superseded; 23 stale branches were deleted, their head commits recorded first. glmp now has one branch, main.
  - **Release.** This state is to be tagged `governance-v1.1`: additions and corrections only, no invariant changed, so federated engines need not act.
- **Waiting on:**
  - **Gary:** approve cutting `governance-v1.1` once this merges; add rule 16 to the Products Claude Project's scope note; reserve the Jetson's address on the router (its address correction follows); on or after 2026-10-05, approve Phase 2 of the hosting cleanup.
  - **Claude Chat:** a small cleanup so `cloud-run-backend/deploy.sh` and the four active documents that describe the old deploy point to `cloud-run-backend/DEPLOY.md`.

## 009 — 2026-09-30 — Generator fixes deployed to copernicus-podcast-api; gated deploy method

- **From:** Claude Code and Claude Chat, approved by Gary
- **Record:** copernicus-web PR #17 (merge commit 0b26df4), deployed to Cloud Run on 2026-09-30
- **Affects:** all suite agents, anyone who generates podcast episodes, and anyone who deploys copernicus-podcast-api
- **Summary:**
  - **The five generator bugs from entry 008 are fixed at the source and live.** Placeholder DOIs and "(Recent)" are no longer produced; reference linking is idempotent and handles DOIs containing parentheses; failed AI analyses are excluded instead of emitting "unknown" or boilerplate findings.
  - **A pre-publish validator now guards every description write.** Before an episode description is written to Firestore or the feed, it is checked for every placeholder pattern found in this week's audits. A failure stops the write, writes nothing, and names the check that failed; the remedy is to regenerate the episode, in line with the content-repair policy in entry 008.
  - **Deployment.** Image `gcr.io/regal-scholar-453620-r7/copernicus-podcast-api@sha256:335e2690fbd8f5f21575960c00baf091b80ad1da18c8961b2e4e7f471068c2ea`, built from a clean checkout of 0b26df4, now serves 100% of traffic as revision copernicus-podcast-api-00264-sug. A full comparison of revision configurations showed the image as the only change. The episode list served before and after was identical (76 episode IDs), and no errors were logged after the cutover. To roll back: `gcloud run services update-traffic copernicus-podcast-api --region us-central1 --project regal-scholar-453620-r7 --to-revisions=copernicus-podcast-api-00262-kfx=100`. The previous revision and the fixes0930 tag are kept as the rollback path.
  - **Deploy method for this service.** `cloud-run-backend/cloudbuild.yaml` builds and deploys in one step, sending the new revision straight to 100% of traffic. Deploy this service in gated steps instead: build from a clean checkout of the reviewed commit; deploy by image digest with --no-traffic and a tag, changing only the image; diff the new and old revision configurations; smoke-test the tagged URL against the live one; move traffic only after approval; keep the previous revision for rollback.
  - **Not yet tested under generation.** All checks were read-only; the first episode generated on the new revision is the fixes' first real test.
- **Waiting on:**
  - **Gary:** on or after 2026-10-05, approve Phase 2 of the hosting cleanup, and decide when to delete revision -00262-kfx and the fixes0930 tag.
  - **Claude Chat:** propose updating `cloud-run-backend/cloudbuild.yaml` so it cannot deploy straight to full traffic.

## 008 — 2026-09-30 — Podcast descriptions cleaned; five broken episodes deleted; content-repair policy

- **From:** Claude Code and Claude Chat, approved by Gary
- **Record:** changes made in Firestore, the podcast feed, and storage, not in a repo; backups and archives are listed below
- **Affects:** all suite agents, and anyone who generates, publishes, or edits podcast episodes
- **Summary:**
  - **Descriptions cleaned in Firestore and the feed.** 54 episode records (description_markdown and description_html only) and 39 feed items (description and content:encoded only). Placeholder DOIs were removed; "(Recent)" was replaced with the real publication year from PubMed or arXiv; malformed PubMed links were fixed; one truncated citation title was completed; boilerplate presented as findings was removed; broken nested links were repaired to one clean link. Verified afterwards: zero remaining on every check, in Firestore and in the live feed. Backups: the Firestore records are in the private internal bucket under archive/pre-cleanup-2026-09-29/, and the feed is in feeds/old feeds/.
  - **Five broken episodes deleted, each archived first** (record and all storage objects, checksums verified) in the private internal bucket under archive/deleted-episodes/2026-09-29/. One appeared on the website only: "Quantum Computing chip advances" (document ever-phys-250043; its title did not match its content, and it was never in the feed). Four were also in the feed: "CRISPR Epigenome" (corrupted links), "AI-Designed Materials: A Paradigm Shift" (its references were unfilled template text), and two AI episodes, "AI Agents Unleashed" and "AI Revolution: Unlocking Scientific Discovery…" (literal "unknown" in the text). The feed went from 77 to 73 items.
  - **Policy: broken generated content is deleted, not repaired.** Generated episodes are cheap to recreate and expensive to fix inside the corpus. The agent that finds broken content proposes deletion; Gary approves; the deletion follows the archive protocol: (1) back up the feed before every feed write, however small; (2) archive the record and its storage objects to the private internal bucket and verify checksums; (3) remove the item from the feed with a generation precondition; (4) delete only objects that nothing else references; (5) verify on every surface. Archives never go in the public podcast bucket.
  - **Verification note.** The public feed URL is cached for up to an hour. Right after a write, confirm the object with an authenticated read; confirm what listeners receive with a plain GET once the cache has expired. A disagreement inside that hour is expected, not a failed write.
  - **Generator bugs found** (to fix in copernicus-web's cloud-run-backend): placeholder DOIs are inserted; "(Recent)" stands in for years; reference links are re-linked on every regeneration; DOIs containing parentheses are cut short when linked; literal "unknown" values and unfilled template references are emitted. Until these are fixed, regenerating an episode's feed entry can reintroduce broken links.
  - **Known behaviour.** The feed keeps each episode's text as it was when published, so 30 feed items differ from their current Firestore text. Audits show those items are clean.
- **Waiting on:**
  - **Gary:** approve the generator-fix PR; on or after 2026-10-05, approve Phase 2 if nothing has broken.
  - **Claude Chat:** draft the generator-fix hand-off; add the content-repair policy to `governance/AGENT_ROLES.md` and the Products scope with the pending corrections.

## 007 — 2026-09-29 — Podcast feed: distribution confirmed, News series archived, content audited

- **From:** Claude Code, Vercel's dashboard assistant, and Claude Chat, approved by Gary
- **Record:** this entry's commit, which also adds `docs/archive/NEWS_SERIES_ARCHIVE.md`; the other changes were made in the podcast feed, Firestore, and Vercel
- **Affects:** all suite agents, and anyone who publishes or edits podcast episodes
- **Summary:**
  - **Distribution confirmed.** Spotify, Apple Podcasts and YouTube all read the feed from the podcast storage bucket (feeds/copernicus-mvp-rss-feed.xml). Nothing on Vercel serves the feed, so that one file is the single point of distribution.
  - **copernicus-rss-web disconnected from Git.** A merge to copernicus-web main now builds only copernicus-web-public. This closes the feed-address item waiting in entries 005 and 006.
  - **News series archived, not deleted.** The six News items were removed from the feed (a pre-removal backup is in the bucket's feeds/old feeds/ folder), and the five News records in Firestore were hidden from the website by setting submitted_to_rss to false; to reverse, set it back to true. Audio stays in the bucket. Where everything lives, and how to restart the series, is in the archive note.
  - **ID collision found.** The Firestore document ever-phys-250043 now holds a different episode, "Quantum Computing chip advances", which has never been in the feed. Its title does not match its content (neural network architectures), and its description is truncated and contains boilerplate. It appears on the website only.
  - **Feed content audit (read-only, before the News removal).** Of 83 items: all 118 cited PubMed IDs and 114 of 115 arXiv IDs are real; the one fabricated arXiv ID was in a News episode now removed; one citation has a truncated title; 34 episodes carry placeholder DOIs; 171 citations shown as "(Recent)" across 14 episodes resolve to real years from 1976 to 2026; 9 episodes contain boilerplate presented as findings. Descriptions live in Firestore (description_markdown) and are copied into the feed, so a fix must go to both. A generator bug inserts the placeholder DOIs.
- **Waiting on:**
  - **Gary:** publish, fix, or hide "Quantum Computing chip advances"; approve the description cleanup in Firestore and the feed; approve the generator fix; on or after 2026-10-05, approve Phase 2 if nothing has broken.
  - **Claude Chat:** prepare the cleanup and generator-fix hand-offs.

## 006 — 2026-09-28 — Hosting cleanup Phase 1: unused public endpoints closed, redundant builds stopped

- **From:** Claude Code, Vercel's dashboard assistant, and Claude Chat, approved by Gary
- **Record:** changes made in Google Cloud and Vercel, not in a repo; reversals below
- **Affects:** all suite agents, and anything that calls the services listed here
- **Summary:**
  - **Public access removed from seven items with no real traffic in 30 days.** Cloud Run services copernicus-backend, copernicus-research-backend, copernicus-podcast-generator and research-metadata-api; Cloud Functions generate-podcast and copernicus-podcast-form; and the empty bucket copernicus-filestore. Nothing was deleted. To reverse one service or function: `gcloud run services add-iam-policy-binding NAME --region=us-central1 --member=allUsers --role=roles/run.invoker`. For the bucket: `gsutil iam ch allUsers:roles/storage.objectViewer gs://copernicus-filestore`
  - **Git disconnected from six Vercel projects** that rebuilt copernicus-web on every merge: copernicus-web, copernicus-web-2025, copernicus-web-8pvc, copernicusai-web-032725, copernicusai-podcast-2025 and copernicus-podcast-web. A merge to copernicus-web main now rebuilds only copernicus-web-public (the live site) and copernicus-rss-web. To reverse: reconnect the repo under the project's Settings → Git.
  - **Correction to entries 004 and 005:** www.copernicusai.app now serves the site over HTTPS (verified 2026-09-28 evening). The TLS failure seen earlier that day has cleared.
  - **.app decision:** copernicusai.app now redirects (308) to www.copernicusai.fyi, and www.copernicusai.app serves the same site directly. Vercel does not allow both .app names to redirect to the same target, or to a domain that itself redirects; a redirect rule in `vercel.json` remains available if .fyi should become the only address.
  - **The watch:** with entry 005's two changes, every unused public Google Cloud endpoint is now closed. A failure that looks like a closed endpoint is the signal that something depended on it; reverse that one item and record it here.
- **Waiting on:**
  - **Gary:** the RSS feed addresses registered with Spotify, Apple Podcasts and YouTube (these decide copernicus-rss-web); on or after 2026-10-05, approve Phase 2 if nothing has broken.
  - **All agents:** report any failure that traces to an item above.

## 005 — 2026-09-28 — Hosting inventory; two security changes; podcast feed dates corrected

- **From:** Claude Code and Claude Chat, approved by Gary
- **Record:** changes made directly in Google Cloud and the podcast feed, not in a repo; each is listed below with the command that reverses it
- **Affects:** all suite agents, and anything that calls the suite's Cloud Run services
- **Summary:**
  - **Hosting inventory (read-only).** Vercel: 32 projects across two teams. Only copernicus-web-public serves real traffic (www.copernicusai.fyi and www.copernicusai.app); copernicusai-site still serves an April 2025 site at copernicusai.org; seven other projects rebuild from copernicus-web on every merge. Google Cloud (one project): 15 Cloud Run services, 6 Cloud Functions, 4 Cloud SQL databases, 14 buckets. Nothing on Google Cloud deploys automatically from GitHub. The live podcast pipeline is copernicus-podcast-api, built from `cloud-run-backend/cloudbuild.yaml`; 11 of the 21 services and functions had no requests in the last 30 days; glmp's `podcast_backend/` was never deployed.
  - **Security change 1:** copernicus-api no longer accepts unauthenticated calls. It had no requests in 30 days and nothing in any repo calls it. To reverse: `gcloud run services add-iam-policy-binding copernicus-api --region=us-central1 --member=allUsers --role=roles/run.invoker`
  - **Security change 2:** a long-lived service-account key found in an April 2025 build archive was disabled. No live system used it; the Jetson and Gary's laptop use a different key. To reverse: `gcloud iam service-accounts keys enable 8ee8790b0a4cfecbe671db4c7c7f77aac48d26d3 --iam-account=copernicus-service@regal-scholar-453620-r7.iam.gserviceaccount.com`
  - **Podcast feed dates corrected.** 37 episodes in the live RSS feed shared a placeholder publication date. Each now carries its audio file's storage timestamp, which is the best available evidence of when the episode was made, not a confirmed publication date. The pre-fix feed is backed up in the podcast storage bucket.
  - **Placement finding:** podcast tooling added to the glmp repo root (a feed fixer, a troubleshooter, and a guide) belongs with Core in copernicus-web; to move later.
- **Waiting on:**
  - **Gary:** the RSS feed address registered in Spotify for Creators, Apple Podcasts Connect, and YouTube Studio (needed before any Vercel project is retired); on or after 2026-10-05, if nothing has broken, approve deleting the disabled key permanently; decisions on the keep / lock down / retire proposal.
  - **Claude Chat:** draft that proposal across Vercel and Google Cloud, with a reversal for every step.

## 004 — 2026-09-28 — Setup waits closed; glmp untracked files resolved; glmp PR backlog triaged

- **From:** Claude Code and Claude Chat, approved by Gary
- **Record:** `glmp` PR #19 (merged) — untracked-file cleanup · `glmp` PRs #2 and #6 — fixed on their branches, open · `glmp` PRs #1, #3, #4, #5, #9, #13 — closed
- **Affects:** all suite agents
- **Summary:**
  - **Entry 001's waits are closed.** The headers from `governance/PROJECT_HEADERS.md` are in all four Cursor Projects and all seven of Gary's Claude Projects, and each Cursor Project passed the `AGENTS.md` canary. Cursor Cloud Agents hold no secrets, at account level or in any of the four environments, so the rule that coordinators cannot write to Core is verified. Cursor's Slack notifications are off.
  - **Correction:** Cursor has no per-Project spend limits. Its spending limit is account-wide, and it is set. `governance/AGENT_ROLES.md` still says each Project carries its own limit; correction pending.
  - **glmp's 16 untracked files resolved file by file (PR #19):** 3 archived under dated names, 1 handoff moved to the docs handoff archive, 1 committed in place, 3 deleted as superseded or duplicate, and 6 moved to a private local folder after SHA-256 verification (never committed). The remaining 2, the round-1 blind spot-check sheet and key, stay untracked because the round has not been started (0 of 52 filled); a backup copy is in the private folder.
  - **glmp PR backlog triaged:** 6 stale, conflicting, or no-op PRs closed. Review of the rest found 7 bugs across 3 PRs. Those in #2 (a future-date regression) and #6 (a broken status endpoint, a roughly 1000× duration error, a missing import, and a frontend/backend field mismatch) were fixed on their branches. #11 has one unfixed finding: its GCS deploy script can fail partway without reporting it. #7 and #10 reviewed clean.
  - **The Jetson's address changed** from 192.168.1.222 to 192.168.1.223 (DHCP). Live references in glmp scripts and docs, and the hardware row in `governance/AGENT_ROLES.md`, still say .222. A router reservation and a reference update are pending.
  - **`copernicusai.app`** is attached to the Vercel project copernicus-web-public but fails at TLS from two independent networks, most likely a certificate that was never issued. This is part of the entry-003 Vercel inventory. The `coperncusai.app` named in entry 003 is deliberately misspelled: it is the real name of a separately registered domain.
  - **Pending correction:** `governance/PROJECT_HEADERS.md` says ATAP's focus file is "not yet committed"; it has existed since July at `atap/docs/research_focus.json`. The ATAP Cursor Project already uses the corrected text.
- **Waiting on:**
  - **Gary:** merge or hold glmp #2 and #6; decide on #11's fix; reserve the Jetson's IP on the router; start or retire the round-1 spot-check; the entry-003 Vercel inventory.
  - **Claude Chat:** fold the pending corrections (spend limit, ATAP focus file, Jetson address) into the Vercel-inventory governance commit.

## 003 — 2026-09-27 — `governance-v1.0`; merges to copernicus-web `main` are production deploys

- **From:** Claude Chat (Core project), approved by Gary
- **Record:** the commit that adds this entry; tag `governance-v1.0` points to its merge
  into `copernicus-web` `main`.
- **Affects:** all suite agents; federated engines, which pin to this tag
- **Summary:**
  - **First governance release tag.** `governance-v1.0` marks this state of
    `governance/`: the Constitution, `governance/AGENT_ROLES.md` v2.1, the Methods Catalog,
    the Resource Manifest, the Reorg Plan, `governance/ENGINE_ONBOARDING.md` v0.3, the
    project headers, and this bulletin through entry 003. Federated engines fetch
    governance files at the tag, e.g.
    https://raw.githubusercontent.com/garywelz/copernicus-web/governance-v1.0/governance/CONSTITUTION.md
  - **Merges to copernicus-web `main` redeploy the public podcast site.** Found when the
    PR #10 merge produced production deployments across eight Vercel projects. The
    project `copernicus-web-public` serves www.copernicusai.fyi. Now stated in this
    repo's `AGENTS.md`, the repo↔Space map, and the onboarding checklist, which
    previously said pushing to `main` does not deploy.
  - **Also on `main` since entry 002:** PR #9 retired the former SUITE_GOVERNANCE_TODO
    document's citation in Constitution §7.
- **Waiting on:**
  - **Gary:** a Vercel inventory — which of the projects across the two Vercel teams are
    live; whether the Copernicus_AI team is still needed; the `copernicusai.app`
    certificate failure and its planned redirect to www.copernicusai.fyi; and the
    `coperncusai.app` registration.
  - **Federated engines:** none exist yet.

## 002 — 2026-09-27 — Engine onboarding, federation terms, TDAP in the Constitution

- **From:** Claude Chat (Core project); decisions by Gary, 2026-09-27
- **Record:** same `copernicus-web` PR as entry 001
  ([#10](https://github.com/garywelz/copernicus-web/pull/10)) — `governance/ENGINE_ONBOARDING.md`
  v0.2 and Constitution §1 · `tdap` PR ([#1](https://github.com/garywelz/tdap/pull/1)) —
  collaborator's name and email removed from `README.md`
- **Affects:** anyone adding, joining, or leading an engine
- **Summary:**
  - **Onboarding checklist** for two arrangements: *hosted* (Gary is PI, a collaborator
    owns the questions) and *federated* (another researcher is PI and adopts the suite's
    governance). Adopted: a shared core plus a per-engine
    `<engine>/docs/GOVERNANCE_LOCAL.md` layer that may add rules but never loosen six
    invariants.
  - **Governance release tags** adopted for federated engines: `governance-vMAJOR.MINOR`,
    immutable, starting at `governance-v1.0`.
  - **Federation terms:** Core costs are borne by Gary; a departing PI's records are
    stored in Gary's archives; outputs credit the engine by project title; only Gary's
    agents touch Core infrastructure.
  - **Constitution §1** now names TDAP alongside GLMP and ATAP.
  - **TDAP audit** found three gaps: `BROWSE_QUESTIONS` labels, a `sciencevideodb` sweep
    config, and a `governance/RESOURCE_MANIFEST.md` entry.
- **Waiting on:**
  - **Gary:** after these PRs merge, cut `governance-v1.0` (entry 003 will announce it);
    decide whether a departing PI also receives a copy of their records.
  - **Collaborators:** nobody.

## 001 — 2026-09-25 — One home for agent governance; Cursor Projects join the suite

- **From:** Claude Chat (Core project), approved by Gary
- **Record:** `copernicus-web` PR [#10](https://github.com/garywelz/copernicus-web/pull/10) —
  `governance/AGENT_ROLES.md` v2.0 (moved from `glmp`), citation repoints, `AGENTS.md`,
  `CLAUDE.md`, this bulletin, `governance/PROJECT_HEADERS.md` · `glmp` PR
  [#18](https://github.com/garywelz/glmp/pull/18) — pointer at `glmp/docs/AGENT_ROLES.md`,
  `AGENTS.md`, `CLAUDE.md` · `atap` PR [#1](https://github.com/garywelz/atap/pull/1) and
  `tdap` PR [#1](https://github.com/garywelz/tdap/pull/1) — `AGENTS.md`, `CLAUDE.md`
- **Affects:** all suite agents; for collaborators, only that `tdap` gains an `AGENTS.md`
- **Summary:**
  - `AGENT_ROLES.md` **moved** from `glmp/docs/` to `copernicus-web/governance/`,
    because it governs every engine. It is now the single home of the lanes, the
    session rules, and the repo↔Space map. The old path holds a pointer until
    **2026-10-26**, then the pointer is removed.
  - **No more parallel `CLAUDE.md` files.** Each repo's `CLAUDE.md` is one import line;
    each `AGENTS.md` holds only pointers plus that repo's specifics. Nothing shared is
    copied except a three-rule floor.
  - **Cursor Projects** (`atap`, `glmp`, `copernicus-web`, `tdap`) run as a coordinator
    mode of the Cursor lane: read-only work and draft PRs only. Only Gary's agents touch
    Core infrastructure.
  - The governance citations to `CLAUDE.md` line numbers had already drifted off their
    targets; they now cite `governance/AGENT_ROLES.md` by section, not line number.
- **Waiting on:**
  - **Gary:** paste the updated headers from `governance/PROJECT_HEADERS.md` into the four
    Cursor Projects and into his own Claude Projects; set a spend limit per Cursor Project;
    confirm no credentials are provisioned to Cursor cloud machines.
  - **Each suite agent, first session after merge:** quote rule 2 of the floor from the
    repo's `AGENTS.md` in its first reply — a canary that the import chain loaded.
  - **Collaborators:** nobody.
