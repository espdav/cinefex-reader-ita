#!/usr/bin/env python3
"""Apply validated story-title translations to issue and home catalogue metadata."""
from __future__ import annotations

import json
import os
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


def apply_story_title_translations(
    issue_data_path: Path,
    catalog_path: Path,
    issue: int,
    translated_titles: list[str],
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
    if len(stories) != len(translated_titles):
        raise ValueError(f"Issue {issue}: translated story title count mismatch")
    source_titles = []
    for index, story in enumerate(stories):
        if not isinstance(story, dict) or not isinstance(story.get("title"), str):
            raise ValueError(f"Issue {issue}: invalid sidebar story at index {index}")
        source_titles.append(story["title"])
    if source_titles != catalogue_titles:
        raise ValueError(f"Issue {issue}: home and sidebar source story titles differ")

    existing_sidebar = [story.get("title_it") for story in stories]
    existing_home = catalogue_issue.get("stories_it")
    if any(value is not None for value in existing_sidebar):
        if existing_sidebar != translated_titles:
            raise ValueError(f"Issue {issue}: refusing to replace existing sidebar title translations")
    if existing_home is not None and existing_home != translated_titles:
        raise ValueError(f"Issue {issue}: refusing to replace existing home title translations")

    for story, title in zip(stories, translated_titles, strict=True):
        story["title_it"] = title
    catalogue_issue["stories_it"] = list(translated_titles)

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
