#!/usr/bin/env python3
"""Apply validated story and article titles to Italian Reader metadata."""
from __future__ import annotations

import json
import os
import re
import tempfile
from pathlib import Path


def _load_assignment(path: Path, variable: str):
    source = path.read_text(encoding="utf-8")
    marker = f"window.{variable}="
    if not source.startswith(marker):
        raise ValueError(f"{path}: expected {marker} assignment at file start")
    payload = source[len(marker):].strip()
    if payload.endswith(";"):
        payload = payload[:-1]
    try:
        value = json.loads(payload)
    except json.JSONDecodeError as exc:
        raise ValueError(f"{path}: invalid {variable} JSON: {exc}") from exc
    return source, marker, value


def _serialize_assignment(source: str, marker: str, value) -> str:
    suffix = "\n" if source.endswith("\n") else ""
    return marker + json.dumps(value, ensure_ascii=False, separators=(",", ":")) + ";" + suffix


def _atomic_replace(path: Path, content: str) -> None:
    descriptor, temporary = tempfile.mkstemp(prefix=f".{path.name}.", dir=path.parent)
    try:
        with os.fdopen(descriptor, "w", encoding="utf-8", newline="") as stream:
            stream.write(content)
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(temporary, path)
    except Exception:
        try:
            os.unlink(temporary)
        except FileNotFoundError:
            pass
        raise


def story_title_sources(sidebar: list[str], home: list[str]) -> list[str]:
    """Titles to translate: those of the sidebar, then those that the home writes in another way."""
    return sidebar + [title for title, other in zip(home, sidebar, strict=True) if title != other]


def split_story_titles(sidebar: list[str], home: list[str], values: list) -> tuple[list, list]:
    """The opposite of story_title_sources: the values for the sidebar and those for the home."""
    others = iter(values[len(sidebar):])
    return list(values[:len(sidebar)]), [values[index] if title == sidebar[index] else next(others)
                                         for index, title in enumerate(home)]


def apply_story_title_translations(
    issue_data_path: Path,
    catalog_path: Path,
    issue: int,
    translated_titles: list[str],
    *, allow_existing_overwrite: bool = False,
) -> bool:
    if not isinstance(issue, int) or issue < 1:
        raise ValueError("Issue number must be a positive integer")
    if not isinstance(translated_titles, list) or not translated_titles:
        raise ValueError("Story title translations must be a non-empty array")
    if any(not isinstance(title, str) or not title.strip() for title in translated_titles):
        raise ValueError("Every translated story title must be a non-empty string")

    data_source, data_marker, data = _load_assignment(issue_data_path, "ISSUE")
    catalog_source, catalog_marker, catalog = _load_assignment(catalog_path, "CATALOG")
    if not isinstance(data, dict) or data.get("issue") != issue or not isinstance(data.get("stories"), list):
        raise ValueError(f"{issue_data_path}: issue/story metadata mismatch")
    if not isinstance(catalog, list):
        raise ValueError(f"{catalog_path}: catalogue must be an array")
    matches = [entry for entry in catalog if isinstance(entry, dict) and entry.get("issue") == issue]
    if len(matches) != 1:
        raise ValueError(f"{catalog_path}: expected exactly one catalogue entry for issue {issue}")
    catalogue_issue = matches[0]
    stories = data["stories"]
    catalogue_titles = catalogue_issue.get("stories")
    if not isinstance(catalogue_titles, list) or len(stories) != len(catalogue_titles):
        raise ValueError(f"Issue {issue}: home and sidebar story inventories differ")
    source_titles = []
    for index, story in enumerate(stories):
        if not isinstance(story, dict) or not isinstance(story.get("title"), str):
            raise ValueError(f"Issue {issue}: invalid sidebar story at index {index}")
        source_titles.append(story["title"])
    if any(not isinstance(title, str) for title in catalogue_titles):
        raise ValueError(f"{catalog_path}: invalid story titles for issue {issue}")
    if len(translated_titles) != len(story_title_sources(source_titles, catalogue_titles)):
        raise ValueError(f"Issue {issue}: translated story title count mismatch")
    sidebar_titles, home_titles = split_story_titles(source_titles, catalogue_titles, translated_titles)

    existing_sidebar = [story.get("title_it") for story in stories]
    existing_home = catalogue_issue.get("stories_it")
    if any(value is not None for value in existing_sidebar):
        if existing_sidebar != sidebar_titles and not allow_existing_overwrite:
            raise ValueError(f"Issue {issue}: refusing to replace existing sidebar title translations")
    if existing_home is not None and existing_home != home_titles and not allow_existing_overwrite:
        raise ValueError(f"Issue {issue}: refusing to replace existing home title translations")
    if existing_sidebar == sidebar_titles and existing_home == home_titles:
        return False

    for story, title in zip(stories, sidebar_titles, strict=True):
        story["title_it"] = title
    catalogue_issue["stories_it"] = home_titles

    new_data = _serialize_assignment(data_source, data_marker, data)
    new_catalog = _serialize_assignment(catalog_source, catalog_marker, catalog)
    changed = new_data != data_source or new_catalog != catalog_source
    if changed:
        _atomic_replace(issue_data_path, new_data)
        try:
            _atomic_replace(catalog_path, new_catalog)
        except Exception:
            _atomic_replace(issue_data_path, data_source)
            raise
    return changed

def apply_article_title_translations(reading_path:Path,issue:int,translated_titles:list[str],*,allow_existing_overwrite:bool=False)->bool:
    if not isinstance(issue,int) or issue<1: raise ValueError("Issue number must be a positive integer")
    if not isinstance(translated_titles,list) or not translated_titles:
        raise ValueError("Article title translations must be a non-empty array")
    if any(not isinstance(title,str) or not title.strip() for title in translated_titles):
        raise ValueError("Every translated article title must be a non-empty string")
    source,marker,data=_load_assignment(reading_path,"CINEFEX_READING")
    if not isinstance(data,dict) or (data.get("issue") is not None and data.get("issue")!=issue) or not isinstance(data.get("articles"),list):
        raise ValueError(f"{reading_path}: issue/article metadata mismatch")
    articles=data["articles"]
    if len(articles)!=len(translated_titles): raise ValueError(f"Issue {issue}: translated article title count mismatch")
    for index,article in enumerate(articles):
        if not isinstance(article,dict) or not isinstance(article.get("title"),str) or not article["title"].strip():
            raise ValueError(f"Issue {issue}: invalid article title at index {index}")
    existing=[article.get("title_it") for article in articles]
    if any(value is not None for value in existing) and existing!=translated_titles and not allow_existing_overwrite:
        raise ValueError(f"Issue {issue}: refusing to replace existing article title translations")
    if existing == translated_titles:
        return False
    for article,title in zip(articles,translated_titles,strict=True): article["title_it"]=title
    updated=_serialize_assignment(source,marker,data)
    if updated==source: return False
    _atomic_replace(reading_path,updated)
    return True


def apply_reader_localization_scripts(index_path: Path) -> bool:
    """Normalize localization script placement around the Reader bootstrap."""
    source = index_path.read_text(encoding="utf-8")
    # Remove every existing copy first: merely checking for presence allowed a
    # stale or manually misplaced tag to bypass the required execution order.
    updated = re.sub(
        r'<script\b(?=[^>]*\bsrc=["\'][^"\']*(?:issue-localization\.js|i18n\.js)[^"\']*["\'])[^>]*></script>',
        "",
        source,
    )
    data_tag = re.search(r'<script\b(?=[^>]*\bsrc=["\']data\.js(?:\?[^"\']*)?["\'])[^>]*></script>', updated)
    reader_tag = re.search(r'<script\b(?=[^>]*\bsrc=["\'][^"\']*reader\.js(?:\?[^"\']*)?["\'])[^>]*></script>', updated)
    if data_tag is None or reader_tag is None:
        raise ValueError(f"{index_path}: cannot locate data.js and reader.js script tags")
    localization = '<script src="../../assets/js/issue-localization.js?v=1"></script>'
    updated = updated[:data_tag.end()] + localization + updated[data_tag.end():]
    reader_tag = re.search(r'<script\b(?=[^>]*\bsrc=["\'][^"\']*reader\.js(?:\?[^"\']*)?["\'])[^>]*></script>', updated)
    if reader_tag is None:
        raise ValueError(f"{index_path}: Reader bootstrap disappeared during localization")
    i18n = '<script src="../../assets/js/i18n.js?v=1"></script>'
    updated = updated[:reader_tag.end()] + i18n + updated[reader_tag.end():]
    if updated != source:
        index_path.write_text(updated, encoding="utf-8")
        return True
    return False
