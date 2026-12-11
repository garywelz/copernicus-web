"""Wiring of the curated script pipeline (curated_script.py) to the checks the episode must pass. Used by the generation service for a curated
run and by the admin script-only dry run. Nothing here writes to a database, a bucket or a feed: the caller decides what to store."""
from __future__ import annotations

import asyncio
from dataclasses import dataclass, field
from typing import Any, Awaitable, Callable, Dict, List, Optional

import curated_checks as cc
import status_sentences
import unattributed_claims as uclaims
import curated_script as csr
import curated_sources as cs
import rejection_log
from curated_attribution import check_attributions_for
from gemini_model import GEMINI_MODEL, log_model_version, rest_payload, rest_request
from named_work_check import CHECK_THINKING_BUDGET, check_naming, check_reply_text, check_request
from script_style import banned_phrase_hits, greeting_hits, prompt_list
from speech_text import notation_problems
from topic_checks import missing_coverage_statements, read_aloud_sentences, uncovered_named_things
from utils.script_validation import calculate_maximum_words_for_duration, calculate_minimum_words_for_duration

NAMING_PASSES = 2          # a supplied script's naming check runs this many times and the papers named are the union (as in the job)
MAX_TRANSIENT_RETRIES = 6      # model errors for the whole run (it makes many more calls than one script did); each is repeated, none counts against the script
WRITER_TEMPERATURE = 0.6
WRITER_MAX_OUTPUT_TOKENS = 12288   # explicit for one section (8192 before #274); a section cut off at the limit raises, it is never used


def make_writer_llm(api_key: str, model: str = GEMINI_MODEL, temperature: float = WRITER_TEMPERATURE, post=None) -> csr.LlmCall:
    """The section writer: the same key, REST call and reply check as the checks, but with a little temperature and room for a section."""

    async def call(system: str, user: str) -> str:
        def run() -> str:
            body = rest_request(user, model, WRITER_MAX_OUTPUT_TOKENS, system=system, temperature=temperature, json_mode=True,
                                thinking_budget_2x=CHECK_THINKING_BUDGET)
            payload = rest_payload(body, api_key, model, timeout=180, post=post)
            log_model_version(model, payload, "writer")
            return check_reply_text(payload)
        return await asyncio.to_thread(run)
    return call


@dataclass
class CuratedGeneration:
    content: Dict[str, Any]
    naming_result: Any
    naming_attempts: List[Dict[str, Any]]
    rejections: List[Dict[str, Any]]
    trace: List[Dict[str, Any]]
    sections: Dict[str, str]
    notes: List[Dict[str, str]]
    plan: List[Dict[str, Any]]
    final_violations: List[Dict[str, Any]] = field(default_factory=list)
    model_calls: Dict[str, int] = field(default_factory=dict)
    referee: Optional[Dict[str, Any]] = None          # the referee's last read (hostile_referee.RefereeResult.to_dict), if it ran
    referee_repair_rounds: int = 0


def quote_sources(run) -> List[str]:
    """The texts a quotation in a script may come from (script_style's attributed-quote exception): every listed source's own text."""
    return [t for t in run.source_texts().values() if t]


def commentary_inputs(run) -> List[Dict[str, Any]]:
    out = []
    for i in run.items:
        if i["class"] == cs.COMMENTARY and i.get("evidence_text"):
            out.append({"pid": run.pids[i["item_id"]], "outlet": i.get("venue") or "", "date": i.get("date") or str(i.get("year") or ""),
                        "title": i.get("title") or "", "text": i["evidence_text"]})
    return out


def diagnostics(diag: Dict[str, Any]) -> Dict[str, Any]:
    """What a failed run leaves for the administrator: model calls, rounds, each section's words against its budget, every check's result. It holds
    no pasted text and no draft note (the trace and the checks never carry them)."""
    builder = diag.get("builder")
    plan = diag.get("plan") or []
    sections = (builder.sections if builder is not None else {}) or {}
    return {"model_calls": dict(diag.get("calls") or {}), "model_calls_total": sum((diag.get("calls") or {}).values()),
            "trace": (diag.get("notes_trace") or []) + (builder.trace if builder is not None else []),
            "section_words": {k: {"words": len(v.split()), **next(({"budget": p["budget"], "lo": p["lo"], "hi": p["hi"]} for p in plan if p["key"] == k), {})}
                              for k, v in sections.items()},
            "checks": diag.get("attempts") or [], "plan": plan, "rejection_count": len(diag.get("rejections") or [])}


async def generate_curated_content(request, research_context, check_llm: csr.LlmCall, writer_llm: csr.LlmCall, job_id: str = "", on_rejection=None,
                                   with_metadata: bool = True, sleep: Callable[[float], Awaitable[Any]] = asyncio.sleep,
                                   referee_calls: Optional[Dict[str, Any]] = None) -> CuratedGeneration:
    """Notes, plan, sections, repair, metadata. Raises csr.NotesError / csr.ScriptRepairFailed (fail closed) or any model error that outlasts the
    transient retries; a pipeline error carries `.diagnostics` (see `diagnostics`). `check_llm` is the temperature-0 JSON call the existing checks use;
    `writer_llm` writes the sections."""
    diag: Dict[str, Any] = {}
    try:
        return await _generate(request, research_context, check_llm, writer_llm, job_id, on_rejection, with_metadata, sleep, diag, referee_calls)
    except csr.ScriptPipelineError as e:
        e.diagnostics = diagnostics(diag)
        raise


async def _generate(request, research_context, check_llm, writer_llm, job_id, on_rejection, with_metadata, sleep, diag, referee_calls=None) -> CuratedGeneration:
    run = research_context.curated
    confirmed = research_context.confirmed_papers
    min_words = calculate_minimum_words_for_duration(request.duration)
    max_words = calculate_maximum_words_for_duration(request.duration)
    commentary = commentary_inputs(run)
    plan = csr.plan_sections(min_words, max_words, has_commentary=bool(commentary))
    rejections: List[Dict[str, Any]] = []
    attempts: List[Dict[str, Any]] = []
    calls: Dict[str, int] = {"notes": 0, "section_writer": 0, "checks": 0, "metadata": 0}
    diag.update(calls=calls, attempts=attempts, rejections=rejections, plan=[p.to_dict() for p in plan])
    transient = {"n": 0}
    state: Dict[str, Any] = {"naming": None, "checks": 0}
    uncovered = uncovered_named_things(request.topic, confirmed)
    withheld = run.private_text_pids()          # commentary and transcribed passages: their text never reaches a rejection record

    def reject(items):
        for i, item in enumerate(items):
            item["seq"] = len(rejections) + i
        rejections.extend(items)
        if on_rejection:
            try:
                on_rejection(items)
            except Exception:
                pass

    async def model_call(stage: str, factory):
        while True:
            try:
                return await factory()
            except csr.ScriptPipelineError:               # the pipeline's own fail-closed errors are never retried
                raise
            except Exception as e:                       # a model error is repeated, not counted against the script
                transient["n"] += 1
                reject([rejection_log.transient_item(state["checks"], stage, e)])
                if transient["n"] > MAX_TRANSIENT_RETRIES:
                    raise
                await sleep(2)

    def counting(llm: csr.LlmCall, key: str) -> csr.LlmCall:
        async def call(system: str, user: str) -> str:
            calls[key] += 1
            return await llm(system, user)
        return call

    def retrying(llm: csr.LlmCall, stage: str) -> csr.LlmCall:
        counted = counting(llm, stage)

        async def call(system: str, user: str) -> str:
            return await model_call(stage, lambda: counted(system, user))
        return call

    check_counted = counting(check_llm, "checks")
    try:
        notes, notes_trace = await csr.distill_notes(retrying(check_llm, "notes"), commentary) if commentary else ([], [])
    except csr.NotesError as e:
        diag["notes_trace"] = [{"stage": "notes", "pid": e.pid, "failed": True, "kinds": sorted({v["kind"] for v in e.violations})}]
        raise
    diag["notes_trace"] = notes_trace
    run.reporting_text = csr.reporting_text(run, notes)         # whose names may be used as a reporting attribution

    async def checker(script: str) -> List[Dict[str, Any]]:
        state["checks"] += 1
        n = state["checks"]
        naming = await model_call("naming_check", lambda: check_naming(script, "", confirmed, check_counted, topic=request.topic))
        naming.violations, exempted = csr.exempt_naming(naming.violations, run, script)     # only a name used as a reporting attribution
        state["naming"] = naming
        bad_notation = notation_problems(script, "")
        banned = banned_phrase_hits(script, "", quote_sources=quote_sources(run))
        greetings = greeting_hits(script)
        read_aloud = read_aloud_sentences(script, request.topic)
        missing_cov = missing_coverage_statements(script, uncovered)
        curated = run.checks(script)
        attribution = None
        if naming.passed:
            named = [c for c in confirmed if c.pid in naming.named_pids]
            attribution = await model_call("attribution_check", lambda: check_attributions_for(script, named, check_counted, curated_run=run))
            reject(rejection_log.attribution_items(n, attribution.checked, withheld))
        # A sentence that credits no source is never read by the attribution check, so the strongest assertions can pass by citing nothing.
        unattributed = uclaims.check(script, confirmed, attributed_quotes=[c.get("quote", "") for c in (attribution.checked if attribution else [])],
                                     withdrawal_on_record=run.has_withdrawal_on_record())
        entry = {"attempt": n, **naming.summary(), "unspeakable_notation": bad_notation,
                 "banned_phrases": [{"phrase": h["phrase"], "matched": h["matched"], "where": h["where"]} for h in banned],
                 "curated_checks": cc.summary(curated), "topic_read_aloud": len(read_aloud), "coverage_statement_missing": missing_cov,
                 "words": len(script.split()), "naming_reporting_attributions_exempt": len(exempted),
                 "unattributed_claims": uclaims.summary(unattributed)}
        if attribution is not None:
            entry["attribution"] = attribution.summary()
        attempts.append(entry)
        status_said = status_sentences.check(script, run)
        viol = csr.collect_violations(naming, attribution, bad_notation, banned, read_aloud, missing_cov, curated, status_said)
        viol += [{"check": v["check"], "kind": v["kind"], "find": v["find"], "message": v["message"]} for v in unattributed]
        viol += [{"check": "greeting", "kind": "greeting_or_sign_off", "find": g["sentence"],
                  "message": f'"{g["sentence"]}" greets the listener or names the programme. The recorded opening and ending do that: '
                             f'open on the subject and end on what to watch.'} for g in greetings]
        reject(rejection_log.naming_items(n, naming.violations) + rejection_log.notation_items(n, bad_notation) + rejection_log.banned_items(n, banned)
               + rejection_log.read_aloud_items(n, read_aloud) + rejection_log.coverage_items(n, missing_cov) + rejection_log.curated_items(n, curated))
        return viol

    builder = csr.ScriptBuilder(retrying(writer_llm, "section_writer"), run, plan, notes, checker, banned=prompt_list(), window=(min_words, max_words))
    diag["builder"] = builder
    try:
        result = await builder.build()
    except csr.ScriptRepairFailed as e:
        reject([{"check": "script_repair", "kind": "repair_failed", "attempt": state["checks"],
                 "remaining": sorted({f"{v['check']}:{v['kind']}" for v in e.violations})}])
        raise
    script = result.script

    # The hostile referee (Gary, 2026-12-01): objections BOTH judges raise feed one repair round, then every check runs again and the referee
    # reads the repaired script. A script that fails a check after that repair fails closed; agreed objections that remain HOLD the episode in
    # the job, before any audio. Single-judge objections never enter repair: they go to the review packet.
    referee_record, referee_rounds = None, 0
    if referee_calls is not None:
        import hostile_referee
        first = await hostile_referee.referee(run, script, calls=referee_calls, sleep=sleep)
        last = first
        if first.agreed and not first.errors:
            referee_rounds = 1
            viol = hostile_referee.as_violations(first)
            reject([{"attempt": state["checks"], "check": "referee", "kind": "agreed_objection", "sentence": v["find"]} for v in viol])
            by, lost = csr.locate(viol, builder.sections)
            repaired, refused = [], []
            for key, vs in by.items():
                section = next(s for s in plan if s.key == key)
                new = await builder.repair_section(section, builder.sections[key], vs)
                if new is not None:
                    builder.sections[key] = new
                    repaired.append(key)
                else:
                    refused.append(key)   # an unusable revision (not the JSON asked for, or it lost passing sentences): recorded (#274)
            builder.trace.append({"stage": "referee_repair", "agreed": len(viol), "repaired": repaired, "refused": refused,
                                  "unlocated": len(lost)})
            if repaired:
                after = await builder.violations_of(builder.sections)
                if after:
                    raise csr.ScriptRepairFailed(after, builder.assemble(builder.sections))
                script = builder.assemble(builder.sections)
                last = await hostile_referee.referee(run, script, calls=referee_calls, sleep=sleep)
        # The referee is not consistent between reads (2026-12-01), so the script that will be voiced is read a second time and only an
        # objection both judges raise in BOTH reads can hold it. A clean first read with no repair is paired with one more read the same way.
        second = await hostile_referee.referee(run, script, calls=referee_calls, sleep=sleep)
        final = hostile_referee.combine(last, second)
        final.first_read, final.repair_rounds = first.summary(), referee_rounds
        referee_record = final.to_dict()

    description_fallback = f"This episode looks at {request.topic}. The sources are listed under References."

    async def validate(title: str, description: str) -> List[str]:
        problems = [f"banned wording \"{h['matched']}\": {h['sentence']}" for h in banned_phrase_hits("", description, quote_sources=quote_sources(run))]
        problems += [v["message"] for v in run.title_checks(title)]
        problems += [f"notation that cannot be read aloud: {p}" for p in notation_problems("", description)]
        problems += [f"status wording \"{v['term']}\": {v['sentence']}" for v in cc.check_status_wording(description, run.results()) if v["kind"] == "forbidden_term"]
        naming = await model_call("naming_check", lambda: check_naming(script, description, confirmed, check_counted, topic=request.topic))
        kept, _ = csr.exempt_naming(naming.violations, run, script)
        problems += [f"the description names a work that is not allowed: {v['quote'][:120]}" for v in kept if v.get("where") == "description"]
        return problems

    meta: Dict[str, Any] = {"title": request.topic, "description": description_fallback, "keywords": []}
    meta_trace: List[Dict[str, Any]] = []
    if with_metadata:
        meta, meta_trace = await csr.write_metadata(
            retrying(check_llm, "metadata"), script, csr.allowed_works_block(run), validate, title_override=run.title,
            fallback_description=description_fallback)
        meta["title"] = meta.get("title") or request.topic
    content = {"title": meta["title"], "script": script, "description": meta["description"], "keywords": meta.get("keywords") or [],
               "research_quality_score": research_context.research_quality_score, "research_sources_used": len(research_context.research_sources),
               "significance": research_context.significance}
    return CuratedGeneration(content=content, naming_result=state["naming"], naming_attempts=attempts, rejections=rejections,
                             trace=notes_trace + result.trace + meta_trace, sections=result.sections, notes=[n.to_dict() for n in notes],
                             plan=[s.to_dict() for s in plan], final_violations=result.checks_final, model_calls=dict(calls),
                             referee=referee_record, referee_repair_rounds=referee_rounds)


# --- a script supplied by an editor -------------------------------------------------------------------------------------------------------------
class SuppliedScriptRejected(csr.ScriptPipelineError):
    def __init__(self, violations: List[Dict[str, Any]]):
        self.violations = list(violations)
        super().__init__("The supplied script failed the checks (" + ", ".join(sorted({f"{v['check']}:{v['kind']}" for v in self.violations})) + "), so no episode was generated.")


@dataclass
class SuppliedCheck:
    passed: bool
    words: int
    min_words: int
    max_words: int
    format_problems: List[str]
    violations: List[Dict[str, Any]]
    entry: Dict[str, Any]
    naming_result: Any = None
    content: Optional[Dict[str, Any]] = None
    model_calls: Dict[str, int] = field(default_factory=dict)
    attribution: Any = None

    @property
    def length_ok(self) -> bool:
        return self.min_words <= self.words <= self.max_words


def supplied_reporting_text(run) -> str:
    """Whose NAMES may be used as a reporting attribution in a supplied script. A generated script has approved notes; a supplied one has none, so
    the text is what the notes are made from: the venue and authors recorded on the list's commentary, and the pasted commentary itself. The
    exemption's own conditions are unchanged (a reporting verb, no title, no year, no "et al.")."""
    texts = " ".join(i.get("evidence_text") or "" for i in run.items if i["class"] == cs.COMMENTARY)
    return csr.reporting_text(run, []) + " " + csr._norm(texts)


def script_format_problems(script: str) -> List[str]:
    lines = [ln.strip() for ln in (script or "").replace("\r", "").split("\n") if ln.strip()]
    if not lines:
        return ["the script is empty"]
    bad = [ln for ln in lines if not csr.SPEAKER_LINE.match(ln)]
    return [f"every line must start with HOST: or EXPERT: ({len(bad)} do not; the first is: {bad[0][:60]})"] if bad else []


async def check_supplied_script(request, research_context, check_llm: csr.LlmCall, script: str, title: str = "", job_id: str = "",
                                with_metadata: bool = False, sleep: Callable[[float], Awaitable[Any]] = asyncio.sleep) -> SuppliedCheck:
    """Every check a generated curated script passes, on a script somebody else wrote: the same checks in the same order as `_generate`'s checker
    (naming with the reporting-attribution exemption, attribution, notation, banned wording, topic read aloud, coverage, every curated check), plus
    the duration window and the line format. Nothing is repaired or rewritten; a violation is reported. With `with_metadata` and a clean script it also
    writes the description and keywords (a model call), as for a generated script. Writes nothing."""
    run = research_context.curated
    confirmed = research_context.confirmed_papers
    min_words = calculate_minimum_words_for_duration(request.duration)
    max_words = calculate_maximum_words_for_duration(request.duration)
    calls: Dict[str, int] = {"checks": 0, "metadata": 0}
    transient = {"n": 0}

    async def model_call(factory):
        while True:
            try:
                return await factory()
            except csr.ScriptPipelineError:
                raise
            except Exception:
                transient["n"] += 1
                if transient["n"] > MAX_TRANSIENT_RETRIES:
                    raise
                await sleep(2)

    async def counted(system: str, user: str) -> str:
        calls["checks"] += 1
        return await check_llm(system, user)

    words = len(script.split())
    fmt = script_format_problems(script)
    run.reporting_text = supplied_reporting_text(run)
    uncovered = uncovered_named_things(request.topic, confirmed)
    # The job names the papers twice (once while it checks the draft, once on the final text) and builds the References from the union. The naming check
    # is a model call, so the passes can differ; two passes here make the attribution check below examine the papers the job could name.
    passes = []
    exempted: List[Dict[str, Any]] = []
    for _ in range(NAMING_PASSES):
        one = await model_call(lambda: check_naming(script, "", confirmed, counted, topic=request.topic))
        one.violations, gone = csr.exempt_naming(one.violations, run, script)
        exempted += gone
        passes.append(one)
    naming = passes[0]
    seen_quotes = {v.get("quote") for v in naming.violations}
    for other in passes[1:]:
        naming.violations += [v for v in other.violations if v.get("quote") not in seen_quotes]
        seen_quotes |= {v.get("quote") for v in other.violations}
    naming.named_pids = [c.pid for c in confirmed if any(c.pid in p.named_pids for p in passes)]
    naming.mentions = [m for p in passes for m in p.mentions]
    bad_notation = notation_problems(script, "")
    banned = banned_phrase_hits(script, "", quote_sources=quote_sources(run))
    greetings = greeting_hits(script)
    read_aloud = read_aloud_sentences(script, request.topic)
    missing_cov = missing_coverage_statements(script, uncovered)
    curated = run.checks(script)
    attribution = None
    if naming.passed:
        named = [c for c in confirmed if c.pid in naming.named_pids]
        attribution = await model_call(lambda: check_attributions_for(script, named, counted, curated_run=run))
    entry = {"attempt": 1, **naming.summary(), "unspeakable_notation": bad_notation,
             "banned_phrases": [{"phrase": h["phrase"], "matched": h["matched"], "where": h["where"]} for h in banned],
             "curated_checks": cc.summary(curated), "topic_read_aloud": len(read_aloud), "coverage_statement_missing": missing_cov,
             "words": words, "naming_reporting_attributions_exempt": len({v.get("quote") for v in exempted}), "naming_passes": len(passes)}
    unattributed = uclaims.check(script, confirmed, attributed_quotes=[c.get("quote", "") for c in (attribution.checked if attribution else [])],
                                 withdrawal_on_record=run.has_withdrawal_on_record())
    entry["unattributed_claims"] = uclaims.summary(unattributed)
    if attribution is not None:
        entry["attribution"] = attribution.summary()
    status_said = status_sentences.check(script, run)
    violations = csr.collect_violations(naming, attribution, bad_notation, banned, read_aloud, missing_cov, curated, status_said)
    violations += [{"check": v["check"], "kind": v["kind"], "find": v["find"], "message": v["message"]} for v in unattributed]
    violations += [{"check": "greeting", "kind": "greeting_or_sign_off", "find": g["sentence"],
                    "message": f'"{g["sentence"]}" greets the listener or names the programme; the recorded opening and ending do that.'}
                   for g in greetings]
    if words > max_words:
        violations.append({"check": "length", "kind": "too_long", "find": None, "message": f"The script has {words} words; the most for this duration is {max_words}."})
    if words < min_words:
        violations.append({"check": "length", "kind": "too_short", "find": None, "message": f"The script has {words} words; the least for this duration is {min_words}."})
    for p in fmt:
        violations.append({"check": "format", "kind": "line_format", "find": None, "message": p})
    for v in run.title_checks(title or run.title or ""):
        violations.append({"check": v["check"], "kind": v["kind"], "find": v["sentence"], "message": v["message"]})
    result = SuppliedCheck(passed=not violations, words=words, min_words=min_words, max_words=max_words, format_problems=fmt, violations=violations,
                           entry=entry, naming_result=naming, model_calls=calls, attribution=attribution)
    if result.passed and with_metadata:
        description_fallback = f"This episode looks at {request.topic}. The sources are listed under References."

        async def validate(t: str, description: str) -> List[str]:
            problems = [f"banned wording \"{h['matched']}\": {h['sentence']}" for h in banned_phrase_hits("", description, quote_sources=quote_sources(run))]
            problems += [f"notation that cannot be read aloud: {p}" for p in notation_problems("", description)]
            problems += [f"status wording \"{v['term']}\": {v['sentence']}" for v in cc.check_status_wording(description, run.results()) if v["kind"] == "forbidden_term"]
            n2 = await model_call(lambda: check_naming(script, description, confirmed, counted, topic=request.topic))
            kept, _ = csr.exempt_naming(n2.violations, run, script)
            problems += [f"the description names a work that is not allowed: {v['quote'][:120]}" for v in kept if v.get("where") == "description"]
            return problems

        async def metadata_llm(system: str, user: str) -> str:
            calls["metadata"] += 1
            return await check_llm(system, user)

        meta, _ = await csr.write_metadata(metadata_llm, script, csr.allowed_works_block(run), validate, title_override=title or run.title,
                                           fallback_description=description_fallback)
        result.content = {"title": title or meta.get("title") or request.topic, "script": script, "description": meta["description"],
                          "keywords": meta.get("keywords") or [], "research_quality_score": research_context.research_quality_score,
                          "research_sources_used": len(research_context.research_sources), "significance": research_context.significance}
    return result
