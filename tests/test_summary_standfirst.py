"""A headline is already visible: summaries should complement it, not echo it."""

import json
from datetime import datetime
from zipfile import ZipFile

import gemini
import pipeline
import pytest
from config import use_settings
from pipeline import EditionConfig, build_edition
from settings_store import Settings

TITLE = "Central bank holds rates"
DETAIL = "The next scheduled decision is in March."
BODY = TITLE + ". " + DETAIL + " The committee published its schedule. " * 8


def story(title=TITLE, content=BODY, **extra):
    return {"title": title, "source": "Wire", "content": content,
            "url": "https://example.com/story", "summary": "", **extra}


@pytest.mark.parametrize("jev", [False, True])
@pytest.mark.allow_jev
def test_writing_paths_share_headline_aware_rule(monkeypatch, jev):
    articles = [story(), story("Only a headline", "ONLY A HEADLINE!"),
                story("Another title", "", rss_snippet="The next report is Tuesday.")]
    calls = []
    monkeypatch.setattr(gemini.jev_triage, "available", lambda: jev)
    monkeypatch.setattr(gemini.jev_triage, "classify_articles", lambda articles: [
        {**a, "skip": False, "relevance": 85-i*10, "relevance_source": "ai"}
        for i, a in enumerate(articles)
    ])
    monkeypatch.setattr(gemini, "_ai_available", lambda: True)

    def fake(instruction, data, label=""):
        calls.append((instruction, data))
        return json.dumps([
            {"id": 0, "summary": TITLE + ". " + DETAIL, "relevance": 85},
            {"id": 1, "summary": "An invented detail.", "relevance": 75},
            {"id": 2, "summary": "The next report is Tuesday.", "relevance": 65},
        ])

    monkeypatch.setattr(gemini, "_call_ai", fake)
    with use_settings(Settings(ai_language="en")):
        results = gemini.process_articles(articles)
    instruction, data = calls[0]
    assert gemini.SUMMARY_RULE in instruction
    assert "More information" in instruction
    assert "Do NOT summarize the story" in instruction
    assert "Start directly with the most useful NEW fact" in instruction
    assert "at most two" in instruction
    assert 'Return summary=""' in instruction
    assert "Never invent" in instruction
    assert "unrelated captions" in instruction
    assert "cut off in a preview" in instruction
    assert "No article body or additional RSS facts supplied" in data
    assert "ONLY A HEADLINE!" not in data
    assert "The next report is Tuesday." in data
    assert [a["summary"] for a in results] == [
        DETAIL, "", "The next report is Tuesday."
    ]


def test_literal_echo_guard_is_conservative_and_preserves_new_fact():
    article = story()
    assert gemini._clean_summary(article, "CENTRAL BANK HOLDS RATES!") == ""
    assert gemini._clean_summary(article, TITLE + ". " + DETAIL) == DETAIL
    assert gemini._clean_summary(article, TITLE + ". " + TITLE + ". " + DETAIL) == DETAIL
    assert gemini._clean_summary(article, None) == ""
    # Referencing the same subject is permitted when the sentence adds detail.
    new = "The central bank holds rates until its March meeting."
    assert gemini._clean_summary(article, new) == new


@pytest.mark.parametrize("placeholder", ["Mais informações", "Mais informações:", "More information.", "MAIS INFORMACOES", "Additional information"])
def test_label_only_response_is_not_content(placeholder):
    assert gemini._clean_summary(story(), placeholder) == ""


def test_pipeline_keeps_new_detail_in_epub_contents_section_and_article(tmp_path, monkeypatch):
    monkeypatch.setattr(pipeline, "fetch_feed", lambda name, url: [story()])
    monkeypatch.setattr(pipeline, "fetch_article_content", lambda url: BODY)

    class Writer:
        def available(self):
            return True

        def call(self, instruction, data, label=""):
            if label == "editorial-tags":
                return '[{"id":0,"section":"economia","tags":["economia"]}]'
            if label:
                return None
            assert gemini.SUMMARY_RULE in instruction
            return json.dumps([{"id": 0, "skip": False, "summary": TITLE + ". " + DETAIL,
                                "relevance": 85, "tipo": "artigo-completo", "temas": ["economia"]}])

    result = build_edition(EditionConfig(
        sources={"Economy": {"Wire": "https://example.com/rss"}},
        output_dir=tmp_path, ai=Writer(), language="en", now=datetime(2026, 12, 31)
    ))
    assert result.article_count == 1
    with ZipFile(result.epub_path) as book:
        for path, css in (
            ("EPUB/cover.xhtml", "toc-dek"),
            ("EPUB/cover_economy.xhtml", "section-dek"),
            ("EPUB/article_economy_01.xhtml", "summary-text"),
        ):
            page = book.read(path).decode()
            assert f'class="{css}">{DETAIL}</p>' in page
            assert f'class="{css}">{TITLE}' not in page

@pytest.mark.parametrize("locale,label", [("pt-BR", "Mais informações"), ("en", "More information")])
def test_all_toc_and_article_rows_show_same_complement_when_available(tmp_path, monkeypatch, locale, label):
    import xml.etree.ElementTree as ET
    titles = ["Central bank holds rates", "Council changes timetable", "No new facts"]
    details = [DETAIL, "The new timetable takes effect in April.", ""]
    def feed(name, url):
        return [story(title=t, content=(d + " Other reporting. " * 10) if d else "",
                      published="") | {"url": f"https://example.com/{i}"} for i,(t,d) in enumerate(zip(titles,details))]
    monkeypatch.setattr(pipeline, "fetch_feed", feed)
    bodies = [(d or titles[i] + ".") + " " + ("Article reporting provides context. " * 100) for i,d in enumerate(details)]
    monkeypatch.setattr(pipeline, "fetch_article_content", lambda url: bodies[int(url[-1])])
    class Writer:
        def available(self): return True
        def call(self, instruction, data, label=""):
            if label == "editorial-tags":
                return json.dumps([{"id":i,"section":"economia","tags":["economia"]} for i in range(3)])
            if label: return None
            assert "More information" in instruction
            return json.dumps([{"id":i,"skip":False,"summary":d,
                    "relevance":90-i*20,"tipo":"artigo-completo","temas":["economia"]} for i,d in enumerate(details)])
    result = build_edition(EditionConfig(
        sources={"Economy":{"Wire":"https://example.com/rss"}},
        output_dir=tmp_path, ai=Writer(), language=locale, now=datetime(2026,12,31)
    ))
    with ZipFile(result.epub_path) as book:
        assert book.testzip() is None
        root = ET.fromstring(book.read("EPUB/cover.xhtml"))
        for row in root.findall(".//{*}td[@class='toc-main']"):
            link = row.find(".//{*}a")
            title = link.text
            idx = titles.index(title)
            dek = row.find("./{*}p[@class='toc-dek']")
            assert (dek.text if dek is not None else "") == details[idx]
            page = ET.fromstring(book.read("EPUB/" + link.attrib["href"]))
            paragraph = page.find(".//{*}p[@class='summary-text']")
            assert (paragraph.text if paragraph is not None else "") == details[idx]
            heading = page.find(".//{*}td[@class='summary-name']")
            assert (heading.text if heading is not None else "") == (label if details[idx] else "")
        assert len(root.findall(".//{*}td[@class='toc-main']")) == 3
