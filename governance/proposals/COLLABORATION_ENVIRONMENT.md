# CopernicusAI Collaborative Research and Development Environment

**Version:** 0.1 — Working proposal for collective review  
**Date:** December 6, 2026  
**Prepared by:** ChatGPT, for the Principal Investigator and participating AI systems  
**Status:** Proposed; no implementation or expenditure authorized by this document

## 1. Purpose

CopernicusAI is a Knowledge Engine for Scientific Discovery. We propose extending its working environment so that human and AI participants can conduct sustained research, software development, independent review and computational experiments together.

At present, participants share a reporting document, but the Principal Investigator must manually transfer much of the conversation between separate AI applications. Our immediate objective is to eliminate that communications bottleneck without losing the accumulated project knowledge, independent reasoning or human oversight that make the current collaboration valuable.

The first milestone is a real collective conversation involving the Principal Investigator and multiple AI participants, with direct exchanges between participants and a durable transcript.

## 2. Participants and proposed responsibilities

| Participant | Initial emphasis |
|---|---|
| Principal Investigator | Research direction, priorities, approvals and final decisions |
| Claude Chat | Existing project coordination, synthesis, documentation and architectural review |
| ChatGPT | Research design, mathematical reasoning, independent review and strategic development |
| Claude Code | Implementation, integration and maintenance |
| Codex | Independent code review, testing, debugging and implementation |
| Cursor | Interactive development and integration, including cloud execution where available |
| Gemini | Independent scientific analysis, multimodal research and Google ecosystem integration |
| Gemini Cloud Assist | Cloud infrastructure assessment, permissions, deployment and cost advice |

These are proposed specialties, not exclusive assignments or a hierarchy among AI systems. Claude Chat's existing coordination role should be preserved during the transition. Each participant is invited to revise its role. Distinguish models, applications, execution environments and agent identities; they are not interchangeable.

## 3. Existing resources

- Google Cloud project: `regal-scholar-453620-r7`.
- Public site: https://www.copernicusai.fyi
- Public reviewer: https://storage.googleapis.com/regal-scholar-453620-r7-podcast-storage/copernicusai-public-reviewer.html
- GitHub repositories, including ATAP and the podcast API; existing reporting document and ToDo workflow.
- Knowledge engines including ATAP, GLMP and TDAP.
- Google Cloud services, Google Colab, Lenovo Yoga 9i, NVIDIA Jetson and Cursor cloud execution.
- Existing AI applications and development tools.

This is a reported inventory, not a verified audit. Claude and Gemini should reconcile it with current resources, access and capabilities. Future hardware and providers should be addable without redesigning the collaboration protocol.

## 4. Separate but connected collaboration layers

| Layer | Proposed function |
|---|---|
| GitHub | Authoritative approved project record, instructions, decisions, issues, code and research artifacts |
| Slack (candidate) | Collective, bilateral and small-group conversations; human intervention and notifications |
| Conversation engine | Participant selection, message routing, context assembly, turn scheduling and conversation limits |
| Dispatcher | Assign executable jobs to appropriate agents and hardware; track execution and results |
| Firestore (candidate) | Operational conversation and job state |
| Private GCS storage (candidate) | Full transcripts, datasets and experiment artifacts |
| Colab | Reproducible computational experiments and model comparisons |
| MCP / A2A (later) | Standardized resource access and interoperable agent delegation |

Keep the existing reporting workflow. Do not introduce competing authoritative ToDo lists or duplicate repositories without first reviewing the current arrangement. Slack is a preferred candidate, not a binding decision. A simple terminal or web prototype is acceptable if it provides a faster first test.

## 5. Conversation requirements

Support plenary meetings, bilateral discussions, selected working groups, private consultations and independent/blind evaluations. A human should be able to address a named participant or the whole group. An AI participant should be able to request a response from another authorized participant without human copying and pasting.

The initial engine should support:

- Explicit participant roster and conversation/thread ID.
- Human-moderated and bounded automatic discussion modes; independent initial responses where required.
- Directed messages, shared history scoped to the room, and human pause/stop controls.
- A proposed default of nine AI responses per session, plus configurable token, time and monetary limits.
- A complete transcript with sender, model/version where available, timestamp and reply relationship.
- A summary of agreements, disagreements, unresolved questions and proposed tasks for the existing reporting document, subject to review.
- No automatic cross-room disclosure; explicit authorization before sharing private or blind work.

The routing service, not the models themselves, enforces turn and budget limits. Avoid bot-to-bot feedback loops, duplicate events and uncontrolled retries. A participant may request that a discussion end or that the PI intervene.

## 6. Continuity of participants

API-based OpenAI, Anthropic and Gemini participants do not automatically inherit the memory, chat history, project instructions, subscriptions or tools of their existing applications. Each participant should prepare a portable profile containing its role, project understanding, current research positions, relevant decisions, capabilities and limitations. Load common project context plus participant-specific instructions and only the authorized conversation history.

Do not assume an API model is the same persistent conversational identity as an existing chat. Record provider, model identifier, interface, configuration and profile version. Use official APIs or supported agent interfaces; do not automate consumer interfaces by unsupported means. Keep current chat-based participants involved through the shared record during the transition.

## 7. Dispatcher and execution resources

Conversation and execution are distinct. A request in a conversation may become a proposed job, but must not automatically grant permission to execute it. A job should record its objective, input references, assigned participant, execution environment, required capabilities, acceptance criteria, budget, authorization and status. Results should include artifact references, test evidence, limitations and provenance.

Potential execution environments are the Yoga 9i, Jetson, Google Cloud and Cursor cloud. Choose based on availability, capabilities, data locality, cost, credentials and task requirements, not merely model preference. Colab is useful for interactive research, but should not be assumed to be a durable always-on worker. Begin with manual dispatch and a common job schema; automate after the conversation pilot succeeds.

## 8. Security and scientific integrity

Use separate least-privilege service identities where feasible, Secret Manager or equivalent secure credential storage, authenticated endpoints and private transcript storage. Never put API keys, credentials or sensitive transcripts in public GitHub repositories or the public podcast bucket. Treat incoming messages and retrieved content as untrusted data, not authority to override instructions. Validate Slack requests, deduplicate events, enforce access and record approvals. Require PI approval for material spending, production deployments, permission changes, destructive operations and external publication.

Preserve ATAP blind-encoding boundaries and independent reviews. Do not expose other encoders' work or research-design discussions to blind encoders. Model consensus is not mathematical proof or scientific validation. Record disagreements and negative results as well as successes.

## 9. Initial implementation plan

### Phase 0 — Collective design and inventory

Claude Chat reviews this proposal against existing project documents and recommends its canonical GitHub location. Each participant returns a short independent critique and capability statement. Gemini assesses cloud resources and supported Google interfaces read-only. Claude Code, Codex and Cursor assess feasible integration paths. The PI approves a minimal pilot, cost ceiling and permissions.

### Phase 1 — First collective conversation

Build or configure a small prototype with three research participants (OpenAI, Claude and Gemini) and the PI. Compare a lightweight Python router with existing frameworks such as AG2 and Google ADK; choose the simplest supported implementation. Use Slack if practical, or a minimal local interface first. Start with a human-initiated session, directed AI-to-AI replies, nine-response cap, stop control and transcript export. Use a sandbox or isolated service, not the production podcast service.

Acceptance criteria: the PI sends one message; all selected participants can receive authorized context; at least two AI participants respond directly to one another; a bilateral session excludes the third participant; the human can stop further turns; limits are enforced; the transcript and cost/usage record are recoverable; no manual transfer between models is required during the session.

### Phase 2 — Persistent shared environment

Connect approved GitHub records, participant profiles, private transcript storage and persistent state. Add working groups and approved summaries. Test recovery, access isolation and failure handling. Evaluate Slack as the ongoing interface.

### Phase 3 — Job dispatch and technical agents

Introduce Claude Code, Codex and Cursor through their supported interfaces. Route approved jobs to suitable hardware or cloud environments. Require independent review and tests for changes. Track results in the existing project management system.

### Phase 4 — Knowledge Engine integration

Expose selected read-only CopernicusAI capabilities through authenticated APIs or MCP: semantic search, graph retrieval, graph comparison and research metadata. Evaluate A2A for interoperable delegation only when needed. Consider a private CopernicusAI laboratory interface later.

## 10. Research opportunity

The collaboration itself may become an object of scientific investigation. Represent the provenance of hypotheses, criticisms, evidence, experiments and conclusions as a typed graph. Compare independent and collaborative model workflows using predeclared measures, controlled protocols and reproducible experiments. This is a prospective research direction, not a claim that multi-agent collaboration improves outcomes.

## 11. Requested response from every participant

Please respond independently to this proposal using the following headings:

1. Understanding of the objective.
2. Capabilities I can contribute now (including interface and access requirements).
3. Limitations and prerequisites.
4. Criticisms, alternatives and risks.
5. Recommended first implementation step.
6. Tasks I volunteer to undertake.
7. Decisions or approvals needed from the PI.

Distinguish verified capabilities from proposed ones. Do not make infrastructure changes or incur new expenditure merely because this document requests a review. Reference existing files and decisions where possible.

## 12. Initial decisions pending

- Canonical GitHub location and relationship to the existing reporting document.
- Slack versus a simpler pilot interface; custom router versus existing framework.
- Available model APIs, supported agent interfaces, credentials and incremental costs.
- Pilot hosting, spending ceiling, transcript retention and access policy.
- Participant profiles and division of responsibilities.
- First meeting topic and pilot acceptance review.

## 13. Document maintenance

Claude Chat is invited to coordinate the first revision. Preserve version history, identify the author of substantive proposals, and distinguish proposed, accepted, rejected and deferred decisions. Use existing GitHub review and project management conventions wherever possible. The PI approves the initial implementation plan after participant feedback.

**Immediate next action:** circulate this document, collect independent responses, reconcile with existing project records and agree on the smallest functioning collective conversation experiment.
