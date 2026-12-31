"""Newspaper desks come from article summaries, not publisher buckets."""
import json
from datetime import datetime
from zipfile import ZipFile

import pipeline
from ai import use_ai_client
from config import use_settings
from editorial_sections import classify_and_group
from pipeline import EditionConfig, build_edition
from settings_store import Settings


class Editor:
    def __init__(self, fail=False):
        self.payloads = []
        self.fail = fail

    def available(self):
        return not self.fail

    def call(self, instruction, stdin_data, label=""):
        if label == "editorial-tags":
            rows = json.loads(stdin_data)
            self.payloads.append(rows)
            return json.dumps([
                {"id": r["id"], "section": "tecnologia", "tags": ["inteligência-artificial", "bogus", "tecnologia"]}
                if "AI model" in r["summary"] else
                {"id": r["id"], "section": "economia", "tags": ["economia"]}
                for r in rows
            ])
        if label.startswith("section-cover") or label.startswith("global-cover"):
            return None
        return json.dumps([
            {"id": i, "summary": "An AI model was released." if "AI" in line else "The central bank changed interest rates.",
             "relevance": 85 - i, "skip": False, "tipo": "artigo-completo"}
            for i, line in enumerate(line for line in stdin_data.splitlines() if line.startswith("["))
        ])


def story(title, summary, category, score=50):
    return {"title": title, "summary": summary, "category": category, "source": category,
            "content": "Unrelated story about soccer. " * 15, "relevance": score, "relevance_source": "ai"}


def test_sources_are_cross_grouped_and_only_summary_is_sent():
    editor = Editor()
    items = [
        story("Misleading soccer headline", "An AI model was released.", "Brazil", 80),
        story("Another headline", "The central bank changed interest rates.", "Tech", 60),
        story("Third headline", "An AI model was released.", "World", 90),
    ]
    with use_settings(Settings(ai_language="en")), use_ai_client(editor):
        groups, updated = classify_and_group(items)
    assert list(groups) == ["Economy", "Technology"]
    assert [a["title"] for a in groups["Technology"]] == ["Third headline", "Misleading soccer headline"]
    assert groups["Technology"][1]["source"] == "Brazil"
    assert groups["Technology"][1]["category"] == "Brazil"
    assert groups["Technology"][1]["temas"] == ["tecnologia", "inteligência-artificial"]
    assert len(updated) == 3
    assert editor.payloads == [[{"id": i, "summary": a["summary"]} for i, a in enumerate(items)]]
    with use_settings(Settings(ai_language="pt-BR")), use_ai_client(editor):
        groups_again, updated_again = classify_and_group(items)
    assert list(groups_again) == ["Economia", "Tecnologia"]
    assert updated_again == []
    assert len(editor.payloads) == 1


def test_offline_fallback_uses_summary_then_source_without_losing_articles():
    items = [
        story("Soccer", "A hospital began a vaccine trial.", "Tech"),
        story("Untitled", "", "World"),
        story("Unknown", "Nothing more is known.", "Other feed"),
    ]
    items[1]["content"] = ""
    with use_settings(Settings(ai_language="en")), use_ai_client(Editor(fail=True)):
        groups, updated = classify_and_group(items)
    assert list(groups) == ["World", "Health", "General"]
    assert sum(map(len, groups.values())) == 3
    assert groups["Health"][0]["temas"][0] == "saúde"
    assert groups["General"][0]["temas"] == ["geral"]
    assert updated == []
    assert all("editorial" not in a for a in items)


def test_malformed_classification_never_discards_stories():
    class Bad(Editor):
        def call(self, *args, **kwargs):
            return '[null, {"id":true,"section":"economia","tags":[]}, {"id":0,"section":[],"tags":{}}, {"id":99,"section":"mundo"}]'
    items = [story("A", "A central bank raised interest rates.", "World")]
    with use_settings(Settings(ai_language="en")), use_ai_client(Bad()):
        groups, updates = classify_and_group(items)
    assert len(groups["Economy"]) == 1
    assert updates == []


def test_generated_epub_has_same_desks_and_tags_in_contents_and_pages(tmp_path, monkeypatch):
    def rss(name, url):
        return [{"title": "AI research" if name == "Wire" else "Interest rates", "content": "A body of news. "*50,
                 "source": name, "url": url, "summary": "", "published": ""}]
    monkeypatch.setattr(pipeline, "fetch_feed", rss)
    monkeypatch.setattr(pipeline, "fetch_article_content", lambda url: "Article body. "*100)
    result = build_edition(EditionConfig(
        sources={"Brazil": {"Wire": "https://example.org/ai"}, "Tech": {"Tech Wire": "https://example.org/economy"}},
        output_dir=tmp_path, ai=Editor(), language="en", now=datetime(2026, 12, 29),
    ))
    assert result.section_counts == {"Economy": 1, "Technology": 1}
    assert result.topic_counts["inteligência-artificial"] == 1
    with ZipFile(result.epub_path) as book:
        contents = book.read("EPUB/cover.xhtml").decode()
        section = book.read("EPUB/cover_technology.xhtml").decode()
        article = book.read("EPUB/article_technology_01.xhtml").decode()
        for page in (contents, section, article):
            assert "Artificial intelligence" in page
            assert "Wire" in page
        assert 'href="cover_technology.xhtml"' in contents
        assert 'href="article_technology_01.xhtml"' in contents
        assert "An AI model was released." in section
        assert "EPUB/cover_brazil.xhtml" not in book.namelist()


def test_classification_is_cached_without_rewriting_original_summary(tmp_path, monkeypatch):
    from test_pipeline import MemoryCache
    cache = MemoryCache()
    fake = Editor()
    article = story("AI research", None, "World", 42)
    article.update({"url": "https://example.org/ai"})
    cache.rows[(article["url"], "en")] = {
        "summary": "An AI model was released.", "relevance": 42,
        "tipo": "artigo-completo", "temas": ["política"],
    }
    monkeypatch.setattr(pipeline, "fetch_feed", lambda n, u: [article.copy()])
    monkeypatch.setattr(pipeline, "fetch_article_content", lambda u: article["content"])
    for folder in ("first", "second"):
        result = build_edition(EditionConfig(
            sources={"World": {"Wire": "https://example.org/rss"}},
            output_dir=tmp_path / folder, ai=fake, language="en", article_cache=cache,
        ))
        assert result.section_counts == {"Technology": 1}
    assert len(fake.payloads) == 1
    row = cache.rows[(article["url"], "en")]
    assert row["editorial"]["section"] == "tecnologia"
    assert row["temas"] == ["política"]
    assert row["relevance"] == 42
    assert row["summary"] == "An AI model was released."
