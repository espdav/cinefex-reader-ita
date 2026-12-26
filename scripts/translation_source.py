#!/usr/bin/env python3
"""Extract authorized native ReadingView text into deterministic translation units.

This module is read-only. It never fetches remote sources, performs OCR, or writes
translation records. Native HTML is accepted only from the issue-local asset
whose byte length and CRC32 match the article metadata in reading.js.
"""
from __future__ import annotations

import json
import re
import zlib
from html.parser import HTMLParser
from pathlib import Path
from typing import Iterator
from urllib.parse import unquote,urlparse

from page_refs import part_ref


class Node:
    __slots__ = ("tag", "attrs", "children", "parent")

    def __init__(self, tag: str, attrs: dict[str, str] | None = None, parent: "Node | None" = None):
        self.tag = tag
        self.attrs = attrs or {}
        self.children: list[Node | str] = []
        self.parent = parent


class TreeParser(HTMLParser):
    VOID = {"area", "base", "br", "col", "embed", "hr", "img", "input",
            "link", "meta", "param", "source", "track", "wbr"}

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.root = Node("#document")
        self.stack = [self.root]

    def handle_starttag(self, tag, attrs):
        node = Node(tag.lower(), {str(k).lower(): (v or "") for k, v in attrs}, self.stack[-1])
        self.stack[-1].children.append(node)
        if tag.lower() not in self.VOID:
            self.stack.append(node)

    def handle_startendtag(self, tag, attrs):
        node = Node(tag.lower(), {str(k).lower(): (v or "") for k, v in attrs}, self.stack[-1])
        self.stack[-1].children.append(node)

    def handle_endtag(self, tag):
        tag = tag.lower()
        for index in range(len(self.stack) - 1, 0, -1):
            if self.stack[index].tag == tag:
                del self.stack[index:]
                return

    def handle_data(self, data):
        if data:
            self.stack[-1].children.append(data)


def descendants(node: Node, tag: str | None = None) -> Iterator[Node]:
    for child in node.children:
        if isinstance(child, Node):
            if tag is None or child.tag == tag:
                yield child
            yield from descendants(child, tag)


def has_image(node: Node) -> bool:
    return any(True for _ in descendants(node, "img"))


def is_image_group(node: Node) -> bool:
    classes = node.attrs.get("class", "").split()
    return (node.tag == "figure" and has_image(node)) or (
        node.tag == "div" and any(name.startswith("img-group") for name in classes) and has_image(node)
    )


EXTRA_TEXT_BLOCKS = {"h1", "h2", "h3", "h4", "h5", "h6", "blockquote", "li",
                     "dt", "dd", "td", "th", "strong", "b", "em", "span", "a", "div"}


def has_ancestor_in(node: Node, roots: set[Node], stop: Node) -> bool:
    parent = node.parent
    while parent is not None and parent is not stop:
        if parent in roots:
            return True
        parent = parent.parent
    return False


def assert_no_unclassified_text(page: Node, issue: int, ref: str, captured: set[Node]) -> None:
    """Fail closed if visible text is outside supported editorial blocks."""
    for node in [page, *descendants(page)]:
        if node in captured or node.tag in {"script", "style", "articletitle", "p"} or is_image_group(node):
            continue
        if node in captured or has_ancestor_in(node, captured, page):
            continue
        parent = node.parent
        supported = False
        while parent is not None and parent is not page:
            if parent.tag in {"articletitle", "p"} or is_image_group(parent):
                supported = True
                break
            parent = parent.parent
        if supported:
            continue
        direct_text = "".join(child for child in node.children if isinstance(child, str))
        if direct_text.strip():
            sample = " ".join(direct_text.split())[:80]
            raise ValueError(
                f"Issue {issue} page {ref}: unsupported visible text in <{node.tag}>: {sample!r}"
            )


BLOCK_TAGS = EXTRA_TEXT_BLOCKS - {"strong", "b", "em", "span", "a"} | {
    "p", "ul", "ol", "table", "section", "article", "figure", "img", "articletitle", "page", "script", "style"}


def adopt_text_between_pages(root: Node) -> None:
    """What is written between the pages belongs to the page before, or to the first one. The Reader does the same."""
    body = next(descendants(root, "body"), root)
    page = None
    before: list[Node | str] = []
    rest: list[Node | str] = []
    for child in body.children:
        if isinstance(child, Node) and child.tag == "page":
            page = child
            rest.append(page)
            adopted, before, position = before, [], 0
        elif page is None:
            before.append(child)
            continue
        else:
            adopted, position = [child], len(page.children)
        page.children[position:position] = adopted
        for node in adopted:
            if isinstance(node, Node):
                node.parent = page
    if page is not None:
        body.children = rest


def wrap_loose_text(page: Node) -> None:
    """Give a paragraph of its own to the text written directly in the page, outside every block.

    A few native files have a paragraph without its opening tag. The inline elements next to the text (drop cap, names)
    belong to it. Runs without letters (rows of asterisks, numbers left by the layout) are not editorial text.
    """
    for node in [page, *descendants(page)]:
        if node.tag == "article-title": # Another spelling of the same element.
            node.tag = "articletitle"
    containers = [page] + [node for node in descendants(page) if node.tag in {"div", "section", "article", "ol", "ul"}
                           and "footer" not in node.attrs.get("class", "").split() and not is_image_group(node)
                           and not any(parent.tag in {"p", "articletitle"} or is_image_group(parent) for parent in ancestors(node, page))
                           and any(child.tag in BLOCK_TAGS for child in descendants(node))]
    for container in containers:
        children: list[Node | str] = []
        run: list[Node | str] = []

        def close_run():
            if any(isinstance(child, str) and child.strip() for child in run):
                block = Node("p", parent=container)
                block.children = list(run)
                if any(character.isalpha() for character in text_content(block)):
                    for child in run:
                        if isinstance(child, Node):
                            child.parent = block
                    children.append(block)
            else:
                children.extend(run)
            run.clear()

        for child in container.children:
            if isinstance(child, str) or not (child.tag in BLOCK_TAGS or has_image(child) or any(
                    inner.tag in BLOCK_TAGS for inner in descendants(child))):
                run.append(child)
            else:
                close_run()
                children.append(child)
        close_run()
        container.children = children


def text_content(node: Node) -> str:
    pieces: list[str] = []
    for child in node.children:
        if isinstance(child, str):
            pieces.append(child)
        elif child.tag == "img":
            continue
        elif child.tag == "br":
            pieces.append("\n")
        else:
            pieces.append(text_content(child))
    lines = []
    for line in "".join(pieces).replace("\r\n", "\n").replace("\r", "\n").split("\n"):
        value = " ".join(line.split())
        lines.append(value)
    while lines and not lines[0]:
        lines.pop(0)
    while lines and not lines[-1]:
        lines.pop()
    result = "\n".join(lines)
    while "\n\n\n" in result:
        result = result.replace("\n\n\n", "\n\n")
    return result


def assignment(path: Path, variable: str) -> dict:
    text = path.read_text(encoding="utf-8")
    marker = f"window.{variable}="
    if marker not in text:
        raise ValueError(f"{path}: missing {marker}")
    raw = text.split(marker, 1)[1].strip()
    if raw.endswith(";"):
        raw = raw[:-1]
    try:
        value = json.loads(raw)
    except json.JSONDecodeError as exc:
        raise ValueError(f"{path}: invalid {variable} JSON: {exc}") from exc
    if not isinstance(value, dict):
        raise ValueError(f"{path}: {variable} must be an object")
    return value


def _verified_tree(root:Path,issue:int,article:dict):
    if not isinstance(article,dict):
        raise ValueError(f"Issue {issue}: invalid article metadata")
    source=article.get("source"); refs=article.get("refs")
    expected_bytes=article.get("sourceBytes"); expected_crc=article.get("sourceCrc")
    if not isinstance(source,str) or not source or not isinstance(refs,list) or not refs:
        raise ValueError(f"Issue {issue} article {article.get('id')}: incomplete source/ref metadata")
    if isinstance(expected_bytes,bool) or not isinstance(expected_bytes,int) or expected_bytes<=0:
        raise ValueError(f"Issue {issue} article {article.get('id')}: invalid sourceBytes")
    if isinstance(expected_crc,bool) or not isinstance(expected_crc,int) or not 0<=expected_crc<=0xFFFFFFFF:
        raise ValueError(f"Issue {issue} article {article.get('id')}: invalid sourceCrc")
    filename=Path(unquote(urlparse(source).path)).name
    if not filename or filename in (".","..") or "/" in filename or "\\" in filename:
        raise ValueError(f"Issue {issue} article {article.get('id')}: unsafe native source filename")
    relative=Path("issues")/str(issue)/"assets"/filename; path=root/relative
    try: data=path.read_bytes()
    except OSError as exc: raise ValueError(f"{relative}: authorized local ReadingView source unavailable: {exc}") from exc
    actual_crc=zlib.crc32(data)&0xFFFFFFFF
    if len(data)!=expected_bytes or actual_crc!=expected_crc:
        raise ValueError(f"{relative}: source integrity mismatch (bytes {len(data)}/{expected_bytes}, CRC32 {actual_crc}/{expected_crc})")
    try: document=data.decode("utf-8-sig")
    except UnicodeDecodeError as exc: raise ValueError(f"{relative}: native source is not valid UTF-8") from exc
    if article.get("format")=="native": # The same corrections of damaged characters that the Reader applies.
        for before,after in (article.get("replacements") or {}).items(): document=document.replace(before,after)
    parser=TreeParser(); parser.feed(document); parser.close()
    return relative,refs,parser


def _raw_text_content(node:Node)->str:
    pieces=[]
    for child in node.children:
        if isinstance(child,str): pieces.append(child)
        elif child.tag=="img": continue
        elif child.tag=="br": pieces.append("\n")
        else: pieces.append(_raw_text_content(child))
    return "".join(pieces)


def _raw_lines(node:Node)->list[str]:
    return [line.strip() for line in re.split(r"[\r\n]+",_raw_text_content(node)) if line.strip()]


def _utf16_units(value:str)->list[int]:
    raw=value.encode("utf-16-le",errors="surrogatepass")
    return [raw[i] | (raw[i+1]<<8) for i in range(0,len(raw),2)]


def _from_utf16_units(units:list[int])->str:
    raw=bytearray()
    for unit in units: raw.extend((unit&255,(unit>>8)&255))
    return bytes(raw).decode("utf-16-le",errors="surrogatepass")


def _js_slice(value:str,start:int,end:int|None=None)->str:
    units=_utf16_units(value); length=len(units)
    a=max(0,min(length,start if start>=0 else length+start))
    b=length if end is None else max(0,min(length,end if end>=0 else length))
    return _from_utf16_units(units[a:max(a,b)])


def _search_index_pages(root:Path,issue:int)->dict[str,str]:
    path=root/"assets/data/search/text"/f"{issue}.js"
    try: source=path.read_text(encoding="utf-8")
    except OSError as exc: raise ValueError(f"Issue {issue}: required local search text index unavailable: {exc}") from exc
    marker=f'CinefexSearchData.register("text/{issue}",'
    if not source.startswith(marker): raise ValueError(f"{path}: unexpected search index registration")
    raw=source[len(marker):].strip()
    if raw.endswith(");"): raw=raw[:-2]
    try: data=json.loads(raw)
    except json.JSONDecodeError as exc: raise ValueError(f"{path}: invalid search index JSON") from exc
    pages=data.get("pages")
    if not isinstance(pages,list): raise ValueError(f"{path}: search index has no page array")
    result={}
    for page in pages:
        if not isinstance(page,list) or len(page)<3 or not isinstance(page[0],str) or not isinstance(page[2],str):
            raise ValueError(f"{path}: malformed indexed page")
        if page[0] in result: raise ValueError(f"{path}: duplicate indexed page {page[0]}")
        result[page[0]]=page[2]
    return result


def _read_flow_part(part:dict,original:str,index_pages:dict[str,str],issue:int,article_id:str)->str:
    source=index_pages.get(str(part.get("index"))) if "index" in part else original
    if source is None: raise ValueError(f"Issue {issue} article {article_id}: recipe index page {part.get('index')} unavailable")
    if "crc" in part:
        actual=zlib.crc32(source.encode("utf-8"))&0xFFFFFFFF
        if actual!=part["crc"]: raise ValueError(f"Issue {issue} article {article_id}: recipe source CRC mismatch for {part.get('index')}")
    start,end=part.get("start"),part.get("end")
    if not isinstance(start,int) or not isinstance(end,int) or start<0 or end<start:
        raise ValueError(f"Issue {issue} article {article_id}: invalid flow recipe range")
    value=_js_slice(source,start,end)
    patches=part.get("patches",[])
    if not isinstance(patches,list): raise ValueError(f"Issue {issue} article {article_id}: invalid flow recipe patches")
    for patch in reversed(patches):
        if not isinstance(patch,list) or len(patch)!=3 or not isinstance(patch[2],str):
            raise ValueError(f"Issue {issue} article {article_id}: malformed flow recipe patch")
        a,b,replacement=patch
        if not isinstance(a,int) or not isinstance(b,int) or a<0 or b<a:
            raise ValueError(f"Issue {issue} article {article_id}: invalid flow recipe patch range")
        value=_js_slice(value,0,a)+replacement+_js_slice(value,b)
    suffix=part.get("suffix","")
    if not isinstance(suffix,str): raise ValueError(f"Issue {issue} article {article_id}: invalid flow recipe suffix")
    return value+suffix


def _normal_caption(value:str,hyphen:bool=True)->str:
    if hyphen: value=re.sub(r"\s*-\s*","-",value)
    return re.sub(r"\s+"," ",value).strip()


def extract_native_article(root: Path, issue: int, article: dict) -> dict:
    """Return source text grouped by Reader page, paragraph, and image caption."""
    if not isinstance(article,dict) or article.get("format")!="native":
        raise ValueError(f"Issue {issue}: native extractor requires format='native'")
    relative,refs,parser=_verified_tree(root,issue,article)

    aliases = article.get("pageAliases") or {}
    adopt_text_between_pages(parser.root)
    # The same page number can be written on more than one part of the source: each part keeps its own text.
    by_ref: dict[str, list[Node]] = {}
    for page in descendants(parser.root, "page"):
        number = page.attrs.get("page-num", "")
        if not number:
            raise ValueError(f"{relative}: missing page-num")
        by_ref.setdefault(str(aliases.get(number, number)), []).append(page)

    normalized_refs = [str(aliases.get(str(ref), ref)) for ref in refs]
    if len(normalized_refs) != len(set(normalized_refs)):
        raise ValueError(f"Issue {issue} article {article.get('id')}: duplicate page refs")
    missing = [ref for ref in normalized_refs if ref not in by_ref]
    if missing:
        raise ValueError(f"Issue {issue} article {article.get('id')}: source pages missing: {', '.join(missing)}")

    output_pages = []
    for ref, page in [(part_ref(ref, index), page) for ref in normalized_refs for index, page in enumerate(by_ref[ref])]:
        wrap_loose_text(page)
        title_nodes = list(descendants(page, "articletitle"))
        if len(title_nodes) > 1:
            raise ValueError(f"Issue {issue} page {ref}: multiple articleTitle elements")
        heading = text_content(title_nodes[0]) if title_nodes else ""

        groups = [node for node in descendants(page) if is_image_group(node)]
        outer_groups = [
            node for node in groups
            if not any(is_image_group(parent) for parent in ancestors(node, page))
        ]
        captions = [value for group in outer_groups if (value := text_content(group)).strip()]
        footer_nodes = [node for node in descendants(page, "div") if "footer" in node.attrs.get("class", "").split()]
        footers = [text_content(node) for node in footer_nodes]

        paragraphs = []
        captured_blocks: set[Node] = set(footer_nodes)
        for block in descendants(page):
            if block in captured_blocks or has_ancestor_in(block, captured_blocks, page):
                continue
            if block.tag == "p":
                if any(is_image_group(parent) for parent in ancestors(block, page)):
                    continue
                value = text_content(block)
                if value:
                    paragraphs.append(value)
                    captured_blocks.add(block)
                continue
            if block.tag not in EXTRA_TEXT_BLOCKS or is_image_group(block) or any(
                parent.tag in {"p", "articletitle"} or is_image_group(parent)
                for parent in ancestors(block, page)
            ) or has_ancestor_in(block, captured_blocks, page):
                continue
            if block.tag == "div":
                if any(
                    child.tag in {"p", "articletitle", "section", "h1", "h2", "h3", "h4", "h5", "h6"}
                    or is_image_group(child)
                    for child in descendants(block)
                ):
                    continue
            value = text_content(block)
            if value:
                paragraphs.append(value)
                captured_blocks.add(block)

        assert_no_unclassified_text(page, issue, ref, captured_blocks)

        # Image-only pages with no visible caption contain nothing to translate.
        # Keep the original page/images in Reader, but do not require an empty record.
        if not heading and not paragraphs and not any(value.strip() for value in captions) and not any(value.strip() for value in footers):
            continue
        output_pages.append({
            "page": ref,
            "source_heading": heading,
            "paragraphs": paragraphs,
            "captions": captions,
            "footers": footers,
        })

    return {
        "issue": issue,
        "article_id": str(article.get("id", "")),
        "source_file": relative.as_posix(),
        "pages": output_pages,
    }


def extract_interactive_article(root:Path,issue:int,article:dict)->dict:
    if article.get("format")!="interactive":
        raise ValueError(f"Issue {issue}: interactive extractor requires format='interactive'")
    relative,refs,parser=_verified_tree(root,issue,article)
    page_nodes=list(descendants(parser.root,"page"))
    pages_lines=[_raw_lines(page) for page in page_nodes]
    if any(not page.attrs.get("page-num") for page in page_nodes):
        raise ValueError(f"{relative}: interactive source has a page without page-num")
    flow=article.get("flow")
    if not isinstance(flow,dict) or not isinstance(flow.get("lines"),list) or not isinstance(flow.get("blocks"),list):
        raise ValueError(f"Issue {issue} article {article.get('id')}: incomplete interactive flow metadata")
    line_parts=[]
    for item in flow["lines"]:
        if not isinstance(item,list) or len(item)!=3:
            raise ValueError(f"Issue {issue}: malformed interactive flow line")
        page_index,line_index,end=item
        if not all(isinstance(v,int) and v>=0 for v in item):
            raise ValueError(f"Issue {issue}: invalid interactive flow line index")
        if page_index>=len(pages_lines) or line_index>=len(pages_lines[page_index]):
            raise ValueError(f"Issue {issue}: interactive source line unavailable")
        line=pages_lines[page_index][line_index]
        if end>len(_utf16_units(line)):
            raise ValueError(f"Issue {issue}: interactive line slice exceeds source line")
        line_parts.append(_js_slice(line,0,end))
    original=str(flow.get("prefix",""))+" ".join(line_parts)
    recipe=flow.get("recipe")
    index_pages={}
    if recipe is not None:
        if not isinstance(recipe,list):
            raise ValueError(f"Issue {issue}: invalid interactive flow recipe")
        if article.get("needsIndex") or any(isinstance(part,dict) and "index" in part for part in recipe):
            index_pages=_search_index_pages(root,issue)
        text="".join(_read_flow_part(part,original,index_pages,issue,str(article.get("id",""))) for part in recipe)
    else:
        text=original
    expected_length=flow.get("length")
    if not isinstance(expected_length,int) or len(_utf16_units(text))!=expected_length:
        raise ValueError(f"Issue {issue} article {article.get('id')}: interactive flow length mismatch")
    removed=flow.get("remove",[])
    if not isinstance(removed,list) or any(not isinstance(i,int) or i<0 for i in removed):
        raise ValueError(f"Issue {issue}: invalid interactive removed-character list")
    units=_utf16_units(text); removed_set=set(removed)
    cuts=flow.get("pageCuts",[])
    if not isinstance(cuts,list) or not cuts:
        raise ValueError(f"Issue {issue}: interactive pageCuts missing")
    normalized_cuts=[]
    for cut in cuts:
        if not isinstance(cut,dict) or not isinstance(cut.get("at"),int) or not isinstance(cut.get("ref"),str):
            raise ValueError(f"Issue {issue}: malformed interactive page cut")
        normalized_cuts.append((cut["at"],cut["ref"]))
    normalized_cuts.sort()
    if any(ref not in refs for _,ref in normalized_cuts):
        raise ValueError(f"Issue {issue}: interactive page cuts do not match article refs")
    def clean(start:int,end:int)->str:
        if start<0 or end<start or end>len(units):
            raise ValueError(f"Issue {issue}: interactive block range outside source")
        value=_from_utf16_units([units[i] for i in range(start,end) if i not in removed_set])
        return _normal_caption(value)
    def page_ref_at(position:int)->str:
        matches=[ref for at,ref in normalized_cuts if at<=position]
        return matches[-1] if matches else str(article.get("startRef") or refs[0])
    page_data={str(ref):{"page":str(ref),"source_heading":"","paragraphs":[],"captions":[],"footers":[]} for ref in refs}
    block_refs=[]
    for block in flow["blocks"]:
        if not isinstance(block,dict) or not isinstance(block.get("start"),int) or not isinstance(block.get("end"),int):
            raise ValueError(f"Issue {issue}: malformed interactive text block")
        start,end=block["start"],block["end"]
        if start<0 or end<start or end>len(units):
            raise ValueError(f"Issue {issue}: invalid interactive text block range")
        first_ref=page_ref_at(start); block_refs.append(first_ref)
        if block.get("title"):
            page_data[first_ref]["paragraphs"].append(str(block["title"]))
        boundaries=[start]+[at for at,_ in normalized_cuts if start<at<end]+[end]
        for a,b in zip(boundaries,boundaries[1:]):
            value=clean(a,b)
            if not value:
                continue
            ref=page_ref_at(a)
            if ref not in page_data:
                raise ValueError(f"Issue {issue}: flow block references unknown page {ref}")
            page_data[ref]["footers" if block.get("credit") else "paragraphs"].append(value)
    for group in article.get("galleries",[]):
        caption=group.get("caption") if isinstance(group,dict) else None
        if not caption:
            continue
        if not isinstance(caption,dict):
            raise ValueError(f"Issue {issue}: invalid interactive gallery caption")
        if caption.get("parts") is not None:
            if not isinstance(caption["parts"],list):
                raise ValueError(f"Issue {issue}: invalid gallery caption parts")
            if any(isinstance(part,dict) and "index" in part for part in caption["parts"]) and not index_pages:
                index_pages=_search_index_pages(root,issue)
            value="".join(_read_flow_part(part,original,index_pages,issue,str(article.get("id",""))) for part in caption["parts"])
        elif "index" in caption:
            if not index_pages:
                index_pages=_search_index_pages(root,issue)
            source=index_pages.get(str(caption["index"]))
            if source is None:
                raise ValueError(f"Issue {issue}: gallery caption index unavailable")
            value=_js_slice(source,int(caption.get("start",0)),int(caption.get("end",len(_utf16_units(source)))))
        else:
            if caption.get("document",0)!=0:
                raise ValueError(f"Issue {issue}: unsupported supplementary gallery caption document")
            page_index=caption.get("page")
            if not isinstance(page_index,int) or page_index<0 or page_index>=len(pages_lines):
                raise ValueError(f"Issue {issue}: gallery caption source page unavailable")
            value=" ".join(pages_lines[page_index])
        replacements=caption.get("replacements",{})
        if not isinstance(replacements,dict):
            raise ValueError(f"Issue {issue}: invalid gallery caption replacements")
        for before,after in replacements.items():
            value=value.replace(before,after)
        value=_normal_caption(value)
        position=group.get("before",group.get("after"))
        if not isinstance(position,int) or position<0 or position>=len(block_refs):
            raise ValueError(f"Issue {issue}: interactive gallery position unavailable")
        if value:
            page_data[block_refs[position]]["captions"].append(value)
    output=[page_data[str(ref)] for ref in refs if any(
        page_data[str(ref)][key] for key in ("paragraphs","captions","footers")
    )]
    return {"issue":issue,"article_id":str(article.get("id","")),"source_file":relative.as_posix(),"pages":output}


def extract_mank_article(root:Path,issue:int,article:dict)->dict:
    if article.get("format")!="mank":
        raise ValueError(f"Issue {issue}: Mank extractor requires format='mank'")
    relative,refs,parser=_verified_tree(root,issue,article)
    by_ref={page.attrs.get("page-num",""):page for page in descendants(parser.root,"page")}
    paragraph_starts=article.get("paragraphs")
    if not isinstance(paragraph_starts,list) or len(paragraph_starts)!=27:
        raise ValueError(f"Issue {issue}: unsupported Mank paragraph map")
    output={str(ref):{"page":str(ref),"source_heading":"","paragraphs":[],"captions":[],"footers":[]} for ref in refs}
    last_fragment=None
    current_kind="paragraphs"
    italic=article.get("italicParagraph",{})
    for index,starts in enumerate(paragraph_starts):
        ref=f"15.{index+1}"
        page=by_ref.get(ref)
        if page is None or ref not in output:
            raise ValueError(f"Issue {issue}: Mank source page {ref} unavailable")
        lines=_raw_lines(page)
        if not isinstance(starts,list) or any(not isinstance(v,int) or v<0 for v in starts):
            raise ValueError(f"Issue {issue}: malformed Mank paragraph starts on {ref}")
        first=index==0
        if first:
            if not lines or lines[0]!=article.get("title") or lines[-1]!="F":
                raise ValueError(f"Issue {issue}: Mank first-page structure changed")
            start_line,end_line=3,len(lines)-1
        else:
            if len(lines)<2 or lines[-2]!="MANK" or lines[-1]!=f"{index+1} / 27":
                raise ValueError(f"Issue {issue}: Mank page footer structure changed on {ref}")
            start_line,end_line=0,len(lines)-2
        if any(v<start_line or v>=end_line for v in starts):
            raise ValueError(f"Issue {issue}: Mank paragraph start outside page text on {ref}")
        boundaries=sorted(set([start_line,*starts,end_line]))
        for a,b in zip(boundaries,boundaries[1:]):
            value=" ".join(lines[a:b])
            value=re.sub(r"\s*-\s*","-",value)
            for before,after in article.get("replacements",{}).items():
                value=value.replace(before,after)
            if first and a==3:
                value="F"+value
            if not value.strip():
                continue
            fresh=a in starts
            is_credit=italic.get("page")==ref and italic.get("start")==a
            kind="footers" if is_credit else current_kind
            if fresh or last_fragment is None:
                kind="footers" if is_credit else "paragraphs"
                output[ref][kind].append(value)
                last_fragment=(ref,kind,len(output[ref][kind])-1)
            else:
                previous_ref,previous_kind,previous_index=last_fragment
                previous=output[previous_ref][previous_kind][previous_index]
                if previous.endswith("-"):
                    output[previous_ref][previous_kind][previous_index]=previous[:-1]
                else:
                    value=" "+value
                if previous_ref==ref and previous_kind==kind:
                    output[ref][kind][previous_index]+=value
                    last_fragment=(ref,kind,previous_index)
                else:
                    output[ref][kind].append(value)
                    last_fragment=(ref,kind,len(output[ref][kind])-1)
            current_kind=kind
    replacements=article.get("captionReplacements",{})
    for group in article.get("galleries",[]):
        caption_ref=str(group.get("caption",""))
        caption_page=by_ref.get(caption_ref)
        if caption_page is None:
            raise ValueError(f"Issue {issue}: Mank gallery caption page {caption_ref} unavailable")
        after=str(group.get("after",""))
        target_ref=after.split(":",1)[0]
        if target_ref not in output:
            raise ValueError(f"Issue {issue}: Mank gallery target page {target_ref} unavailable")
        value=_normal_caption(_raw_text_content(caption_page),hyphen=False)
        for before,after_value in replacements.items():
            value=value.replace(before,after_value)
        if value:
            output[target_ref]["captions"].append(value)
    pages=[output[str(ref)] for ref in refs if any(output[str(ref)][key] for key in ("paragraphs","captions","footers"))]
    return {"issue":issue,"article_id":str(article.get("id","")),"source_file":relative.as_posix(),"pages":pages}


def ancestors(node: Node, stop: Node) -> Iterator[Node]:
    parent = node.parent
    while parent is not None and parent is not stop:
        yield parent
        parent = parent.parent


def extract_issue_native_sources(root: Path, issue: int) -> list[dict]:
    config_path=root/"issues"/str(issue)/"reading.js"
    config=assignment(config_path,"CINEFEX_READING")
    if config.get("issue")!=issue or not isinstance(config.get("articles"),list):
        raise ValueError(f"{config_path}: invalid issue/article structure")
    from indexed_translation_source import extract_indexed_article
    extractors={"native":extract_native_article,"interactive":extract_interactive_article,"mank":extract_mank_article,"indexed":extract_indexed_article}
    extracted=[]
    for article in config["articles"]:
        format_name=article.get("format")
        extractor=extractors.get(format_name)
        if extractor is None:
            raise ValueError(f"Issue {issue} article {article.get('id')}: unsupported ReadingView format {format_name!r}")
        extracted.append(extractor(root,issue,article))
    if not extracted or not any(article["pages"] for article in extracted):
        raise ValueError(f"Issue {issue}: no translatable editorial text found in authorized ReadingView sources")
    return extracted
