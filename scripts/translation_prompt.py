#!/usr/bin/env python3
"""Build and validate constrained translation requests for native Reader pages."""
from __future__ import annotations

import json


def build_translation_prompt(issue: int, article: dict, pages: list[dict]) -> str:
    if not pages:
        raise ValueError("A translation request must contain at least one source page")
    payload_pages = []
    for page in pages:
        if not isinstance(page, dict):
            raise ValueError("Source page must be an object")
        paragraphs = page.get("paragraphs")
        captions = page.get("captions")
        if not isinstance(paragraphs, list) or not isinstance(captions, list):
            raise ValueError(f"Issue {issue} page {page.get('page')}: invalid source blocks")
        payload_pages.append({
            "page": str(page.get("page", "")),
            "source_heading": str(page.get("source_heading", "")),
            "paragraphs": paragraphs,
            "captions": captions,
        })
    if any(not page["page"] for page in payload_pages):
        raise ValueError("Every source page must have a page reference")
    source = {
        "issue": issue,
        "article_id": str(article.get("id", "")),
        "article_title": str(article.get("title", "")),
        "author": str(article.get("author", "")),
        "pages": payload_pages,
    }
    return (
        "Sei un traduttore editoriale professionista dall'inglese all'italiano per la rivista Cinefex. "
        "Traduci esclusivamente il materiale fornito qui sotto.\n\n"
        "REQUISITI OBBLIGATORI\n"
        "1. Traduci integralmente ogni paragrafo e ogni didascalia: non riassumere, non omettere e non aggiungere fatti.\n"
        "2. Restituisci esattamente lo stesso numero di pagine, paragrafi e didascalie, nello stesso ordine. "
        "Ogni elemento dell'array paragraphs corrisponde a un singolo paragrafo sorgente; ogni elemento captions "
        "corrisponde a un gruppo immagine sorgente. Non unire né dividere elementi.\n"
        "3. Le didascalie restano distinte dal testo editoriale. Non spostarle nei paragrafi.\n"
        "4. Conserva nomi di persone, aziende, studi, marchi e termini tecnici quando sono nomi propri. "
        "Star Wars deve restare sempre Star Wars. Per i titoli di film, serie, libri e opere usa il titolo "
        "italiano ufficiale solo se lo conosci con certezza; altrimenti conserva il titolo originale.\n"
        "5. Mantieni significato, fatti, citazioni, tono e voce dell'autore. Scrivi un italiano idiomatico e "
        "scorrevole, senza calchi, abbellimenti o interpretazioni. Non alterare numeri, date, misure o relazioni.\n"
        "6. Se source_heading è vuoto, heading deve essere la stringa vuota. Se è presente, traducilo fedelmente. "
        "Non tradurre o modificare l'autore.\n"
        "7. Esegui un controllo finale bilingue per omissioni/aggiunte e una revisione monolingue dell'italiano.\n\n"
        "FORMATO DI USCITA: restituisci soltanto un oggetto JSON valido, senza Markdown, code fence o commenti, "
        "con questa struttura esatta: "
        '{"pages":[{"page":"numero","heading":"titolo tradotto o stringa vuota",'
        '"paragraphs":["paragrafo 1"],"captions":["didascalia 1"]}]} . '
        "Non includere autore, URL, immagini, source_file o altri campi.\n\n"
        "MATERIALE SORGENTE (JSON):\n"
        + json.dumps(source, ensure_ascii=False, separators=(",", ":"))
    )


def parse_translation_response(response: str, source_pages: list[dict]) -> list[dict]:
    raw = response.strip()
    if raw.startswith("```") and raw.endswith("```"):
        lines = raw.splitlines()
        if len(lines) < 3:
            raise ValueError("Copilot returned an incomplete code fence")
        raw = "\n".join(lines[1:-1]).strip()
    try:
        payload = json.loads(raw)
    except json.JSONDecodeError as exc:
        raise ValueError(f"Copilot response is not strict JSON: {exc}") from exc
    if not isinstance(payload, dict) or set(payload) != {"pages"} or not isinstance(payload["pages"], list):
        raise ValueError("Copilot response must contain only a pages array")
    if len(payload["pages"]) != len(source_pages):
        raise ValueError("Copilot changed the number of source pages")

    validated = []
    for source, translated in zip(source_pages, payload["pages"], strict=True):
        if not isinstance(translated, dict) or set(translated) != {"page", "heading", "paragraphs", "captions"}:
            raise ValueError("Translated page has an invalid or unexpected schema")
        page_ref = str(source.get("page", ""))
        if translated["page"] != page_ref:
            raise ValueError(f"Copilot changed page order or identity at {page_ref}")
        heading = translated["heading"]
        if not isinstance(heading, str) or (bool(source.get("source_heading")) != bool(heading.strip())):
            raise ValueError(f"Issue page {page_ref}: translated heading is missing or unexpected")
        paragraphs = translated["paragraphs"]
        source_paragraphs = source.get("paragraphs")
        if not isinstance(paragraphs, list) or len(paragraphs) != len(source_paragraphs):
            raise ValueError(f"Issue page {page_ref}: paragraph count does not match the source")
        if any(not isinstance(value, str) or not value.strip() for value in paragraphs):
            raise ValueError(f"Issue page {page_ref}: paragraph translation is empty or invalid")
        captions = translated["captions"]
        source_captions = source.get("captions")
        if not isinstance(captions, list) or len(captions) != len(source_captions):
            raise ValueError(f"Issue page {page_ref}: caption count does not match the source")
        if any(not isinstance(value, str) for value in captions):
            raise ValueError(f"Issue page {page_ref}: caption translation is invalid")
        validated.append({
            "page": page_ref,
            "heading": heading,
            "paragraphs": paragraphs,
            "captions": captions,
        })
    return validated


def build_story_titles_prompt(issue: int, stories: list[dict]) -> str:
    if not stories or any(not isinstance(item, dict) or not isinstance(item.get("title"), str)
                          or not item["title"].strip() for item in stories):
        raise ValueError("Story metadata must contain non-empty source titles")
    payload = [{"index": index, "title": item["title"]} for index, item in enumerate(stories)]
    return (
        "Traduci in italiano i titoli delle storie della rivista Cinefex. "
        "Restituisci soltanto JSON valido nel formato "
        '{"titles":["titolo 1","titolo 2"]}. '
        "Mantieni l'ordine e lo stesso numero di titoli. Usa il titolo ufficiale italiano "
        "di film, serie e opere soltanto quando è certo; altrimenti conserva l'originale. "
        "Star Wars deve restare sempre Star Wars. Non modificare nomi propri di persone, "
        "aziende, studi o marchi. Nei titoli tradotti non usare il trattino lungo; "
        "se serve un trattino usa quello breve. Non aggiungere spiegazioni. "
        f"Fascicolo {issue}. Titoli sorgente: "
        + json.dumps(payload, ensure_ascii=False, separators=(",", ":"))
    )


def parse_story_titles_response(response: str, stories: list[dict]) -> list[str]:
    raw = response.strip()
    if raw.startswith("```") and raw.endswith("```"):
        lines = raw.splitlines()
        if len(lines) < 3:
            raise ValueError("Copilot returned an incomplete code fence")
        raw = "\\n".join(lines[1:-1]).strip()
    try:
        payload = json.loads(raw)
    except json.JSONDecodeError as exc:
        raise ValueError(f"Story-title response is not strict JSON: {exc}") from exc
    if not isinstance(payload, dict) or set(payload) != {"titles"}:
        raise ValueError("Story-title response must contain only a titles array")
    titles = payload["titles"]
    if not isinstance(titles, list) or len(titles) != len(stories):
        raise ValueError("Story-title count does not match the source")
    if any(not isinstance(value, str) or not value.strip() for value in titles):
        raise ValueError("Story-title translation contains an empty or invalid value")
    for story, title in zip(stories, titles, strict=True):
        if story["title"] == "Star Wars" and title != "Star Wars":
            raise ValueError("Star Wars must remain unchanged")
        if "–" in title:
            raise ValueError("Long dash is forbidden in translated work titles")
    return titles
