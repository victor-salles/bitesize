"""The article cache: AI output per article URL and language, shared by every user.

Implements `pipeline.ArticleCache` on top of `core.Article`.
"""

import hashlib
from typing import Optional

from core.models import Article
from gemini import OPTIONAL_AI_FIELDS, SUMMARY_PROMPT_VERSION, summary_source


def _text(art: dict) -> str:
    return summary_source(art)


def text_hash(art: dict) -> str:
    # The headline is part of the writing input, not just display metadata.
    # Version old entries out lazily as they recur; no migration or bulk rewrite.
    inputs = "\0".join((SUMMARY_PROMPT_VERSION, art.get("title") or "", _text(art)))
    return hashlib.sha256(inputs.encode("utf-8")).hexdigest()


class DatabaseArticleCache:
    def get(self, art: dict, language: str) -> Optional[dict]:
        row = Article.objects.filter(url=art["url"], language=language).first()
        if row is None:
            return None
        if row.text_hash != text_hash(art):
            # An old ad skip does not depend on the summary prompt. Preserve
            # that decision only if its legacy source hash and headline match,
            # avoiding unnecessary reclassification for a prompt-only change.
            legacy_text = art.get("content") or art.get("title") or ""
            legacy_hash = hashlib.sha256(legacy_text.encode("utf-8")).hexdigest()
            if (row.skipped and row.title == (art.get("title") or "")[:500]
                    and row.text_hash == legacy_hash):
                return {"skip": True}
            return None
        if row.skipped:
            return {"skip": True}
        if row.score is None:
            return None
        return {
            "skip": False,
            "summary": row.summary,
            "relevance": int(row.score),
            "tipo": row.tags.get("tipo"),
            "temas": list(row.tags.get("temas", [])),
            # Rows are shared across users and outlive prompt changes: a missing field stays missing.
            **{key: row.tags[key] for key in OPTIONAL_AI_FIELDS if row.tags.get(key)},
        }

    def put(self, art: dict, language: str, result: dict) -> None:
        skipped = bool(result.get("skip"))
        Article.objects.update_or_create(
            url=art["url"],
            language=language,
            defaults={
                "title": (art.get("title") or "")[:500],
                "source": (art.get("source") or "")[:120],
                "text_length": len(_text(art)),
                "text_hash": text_hash(art),
                "skipped": skipped,
                "summary": "" if skipped else (result.get("summary") or ""),
                "score": None if skipped else result.get("relevance"),
                "tags": {} if skipped else {
                    "tipo": result.get("tipo"),
                    "temas": list(result.get("temas") or []),
                    **{key: result[key] for key in OPTIONAL_AI_FIELDS if result.get(key)},
                },
            },
        )
