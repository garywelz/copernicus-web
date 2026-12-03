"""A page an institution publishes about its own rules or its own listing gets a line that says whose page it is, not the ordinary
public-statement line (BULLETIN 060, amending 057; Gary, 2026-12-02). The ordinary line stays for every other public statement: a person's
announcement, a declaration several people signed, and an organisation's statement hosted somewhere other than its own site."""
import status_sentences as ss


def statement(title, authors, url, **extra):
    item = {"item_id": title[:12], "class": "public_statement", "title": title, "authors": list(authors),
            "confirmation": {"status": "confirmed", "url": url, "final_url": url}, "url": url}
    item.update(extra)
    return item


CLAY_RULES = statement("Rules for the Millennium Prize Problems", ["Clay Mathematics Institute"],
                       "https://www.claymath.org/millennium-problems/rules/", date="2018-09-26")
CLAY_RH = statement("Riemann Hypothesis", ["Clay Mathematics Institute"],
                    "https://www.claymath.org/millennium-problems/riemann-hypothesis/", date="2026-11-30")
REMARK = statement("Remark on a Lean proof of the Riemann Hypothesis", ["Levent Alpöge"], "https://alpo.ge/remark.pdf", date="2026-11-20")
DECLARATION = statement("A declaration", ["Ada Lovelace", "Alan Turing", "Emmy Noether"], "https://example.org/declaration", date="2026-01-02")
ELSEWHERE = statement("An institute's statement, hosted elsewhere", ["Clay Mathematics Institute"],
                      "https://some-blog.example.com/posts/clay", date="2026-01-02")


def test_the_institutions_own_page_says_whose_page_it_is():
    assert ss.own_page_institution(CLAY_RULES) == "Clay Mathematics Institute"
    clause = ss.clause_for(CLAY_RULES, "ok")
    assert clause == "the Clay Mathematics Institute's own page"
    assert "peer review" not in clause


def test_the_listing_page_too():
    assert ss.clause_for(CLAY_RH, "ok") == "the Clay Mathematics Institute's own page"


def test_gary_s_sentence_contains_the_clause():
    # the line as Gary wrote it, said after a sentence that names the page
    assert ss._flat(ss.clause_for(CLAY_RH, "ok")) in ss._flat("This is the Clay Mathematics Institute's own page.")


def test_a_person_s_statement_keeps_the_ordinary_line():
    assert ss.own_page_institution(REMARK) is None
    assert ss.clause_for(REMARK, "ok") == ss.PUBLIC_STATEMENT_CLAUSE


def test_a_signed_declaration_keeps_the_ordinary_line():
    assert ss.own_page_institution(DECLARATION) is None
    assert ss.clause_for(DECLARATION, "ok") == ss.PUBLIC_STATEMENT_CLAUSE


def test_an_organisations_statement_hosted_elsewhere_keeps_the_ordinary_line():
    assert ss.own_page_institution(ELSEWHERE) is None
    assert ss.clause_for(ELSEWHERE, "ok") == ss.PUBLIC_STATEMENT_CLAUSE


def test_a_statement_with_no_address_keeps_the_ordinary_line():
    bare = statement("No address", ["Clay Mathematics Institute"], "")
    bare["confirmation"] = {"status": "confirmed"}
    bare["url"] = ""
    assert ss.own_page_institution(bare) is None


def test_the_article_is_used_only_where_the_name_takes_one():
    assert ss.own_page_clause("Clay Mathematics Institute") == "the Clay Mathematics Institute's own page"
    assert ss.own_page_clause("Anthropic") == "Anthropic's own page"
    assert ss.own_page_clause("The Royal Society") == "The Royal Society's own page"


def test_the_date_line_still_follows():
    # the page's date provenance is unchanged by the new clause
    assert ss.follow_for(CLAY_RULES).startswith("The date, 26 September 2018, is as given by")
    sentence = ss.sentence_for(CLAY_RULES, "ok")
    assert "is the Clay Mathematics Institute's own page." in sentence
    assert "26 September 2018" in sentence


def test_the_new_clause_has_no_collective_plural():
    assert ss.collective_clause_for(ss.clause_for(CLAY_RH, "ok")) is None
