#!/usr/bin/env python3
"""
Deterministic AI-Slop, Structure & Link-Integrity Linter for Resumes (v1.3.0).
Engineering-first by default, with opt-in `--profile general` for non-tech roles.
Zero external dependencies (Python 3.9+ stdlib only).

Checks linguistic AI slop, structural/formatting tells, AND link/encoding integrity:
- Banned AI buzzwords & inflated verbs (supports --allow & inline <!-- slop-ignore -->)
- Non-tech corporate fluff under --profile general ("results-oriented", "team player", etc.)
- Trailing gerund clauses (", ensuring...", ", enabling...")
- Rule-of-Three abstract noun chains
- Bold lead-in bullet spam ("- **Topic:** ...") outside Skills
- Passive/weak bullet openers ("Responsible for", "Worked on", ...)
- Outdated sections (Career Objective, Declaration, Hobbies, etc.; References allowed in --profile general)
- Emoji / decorative icon clutter & stray PDF Private-Use-Area glyphs
- Raw bare URLs (https://...) in visible text
- Unlinked anchor labels (GitHub, LinkedIn, Portfolio, Kaggle, LeetCode, etc., or ↗ without a link)
- Unlinked personal/open-source project entries (warns in engineering profile unless Private/NDA)
- Redirect wrappers & tracking URLs (google.com/url?q=, safelinks, bit.ly, utm_*)
- Leftover template placeholder URLs (example.com, username, #)
- Skill self-ratings / progress bars (90%, 4/5, stars)
- Bullet word caps, bullet density per role (resets on ### & bold role headers), total words
- Zero-dependency PDF /URI & DOCX OpenXML link extraction with redirect detection (--extract-links)

Usage:
    python scripts/slop_linter.py resume.md
    python scripts/slop_linter.py resume.md --strict --json
    python scripts/slop_linter.py hr_resume.md --profile general --strict
    python scripts/slop_linter.py resume.md --allow deterministic
    python scripts/slop_linter.py resume.pdf --extract-links
    python scripts/slop_linter.py resume.docx --extract-links
"""

from __future__ import annotations

import argparse
import json
import re
import sys
import xml.etree.ElementTree as ET
import zipfile
import zlib
from collections import Counter
from dataclasses import asdict, dataclass
from pathlib import Path
from urllib.parse import parse_qs, unquote, urlencode, urlparse, urlunparse

BANNED_WORDS: tuple[str, ...] = (
    # Overused AI verbs
    "spearheaded",
    "orchestrated",
    "leveraged",
    "fostered",
    "championed",
    "pioneered",
    "catalyzed",
    "synergized",
    "bolstered",
    "elevated",
    "harnessed",
    "streamlined",
    "revolutionized",
    "delved",
    "masterminded",
    "supercharged",
    # Empty adjectives & filler nouns
    "robust",
    "seamless",
    "seamlessly",
    "deterministic",
    "granular",
    "cutting-edge",
    "pixel-perfect",
    "high-performance",
    "mission-critical",
    "state-of-the-art",
    "bespoke",
    "holistic",
    "innovative",
    "next-generation",
    "world-class",
    "synergy",
    "paradigm",
    "tapestry",
)

# Additional corporate filler checked ONLY when --profile general is enabled
GENERAL_FLUFF_PHRASES: tuple[str, ...] = (
    "results-oriented",
    "detail-oriented",
    "hardworking",
    "hard-working",
    "self-motivated",
    "team player",
    "go-getter",
    "dynamic professional",
    "proven track record",
    "fast-paced environment",
    "think outside the box",
    "wear many hats",
    "go above and beyond",
)

GERUND_TAIL_RE = re.compile(
    r",\s*(ensuring|enabling|driving|facilitating|resulting in|allowing|"
    r"fostering|leading to|maximizing|minimizing|delivering|creating|streamlining)\b",
    re.IGNORECASE,
)

RULE_OF_THREE_RE = re.compile(
    r"\b[a-z-]+(?:ity|ance|ence|ment|tion|ness|ing)\b,\s+"
    r"(?:[a-z-]+\s+)?[a-z-]+(?:ity|ance|ence|ment|tion|ness|ing)\b,\s+and\s+"
    r"(?:[a-z-]+\s+)?[a-z-]+(?:ity|ance|ence|ment|tion|ness|ing)\b",
    re.IGNORECASE,
)

PASSIVE_OPENER_RE = re.compile(
    r"^(responsible for|worked on|assisted (?:in|with)|helped (?:to|with)|"
    r"tasked with|involved in|participated in|duties included)\b",
    re.IGNORECASE,
)

# Matches "- **Bold Label:** ..." or "- **Bold Label**: ..." (classic LLM bullet formatting)
BOLD_LEADIN_RE = re.compile(
    r"^\s*(?:[-*•])\s+(?:\*\*[^*]{2,45}:\*\*|\*\*[^*]{2,45}\*\*\s*[:\-])\s+"
)

# Matches bold or linked role/project headers such as "**Software Engineer** | Acme Corp"
BOLD_ENTRY_HEADER_RE = re.compile(
    r"^(?:\*\*[^*]{2,220}\*\*|\[[^\]\n]{2,140}\]\([^)\n]+\))"
    r"(?:\s*[|·•–—-]|\s*\([^)]+\)|\s*$)"
)

HEADING_RE = re.compile(r"^(#{1,6})\s+(.*)$")
BULLET_PREFIX_RE = re.compile(r"^\s*(?:[-*•])\s+(.*)$")
MD_LINK_RE = re.compile(r"\[([^\]]+)\]\([^)]+\)")
MD_VALID_LINK_RE = re.compile(
    r"\[[^\]]+\]\((?:https?://|mailto:|tel:)[^)\s]+\)", re.IGNORECASE
)
HTML_COMMENT_RE = re.compile(r"<!--.*?-->")
SLOP_IGNORE_RE = re.compile(r"<!--\s*slop-ignore\s*-->", re.IGNORECASE)
MD_STYLE_RE = re.compile(r"[`*_~]+")
RAW_URL_RE = re.compile(r"https?://[^\s)\]>\"']+", re.IGNORECASE)

# Common profile, social, blog, competitive-programming, publication & certification domains
SHORT_HANDLE_DOMAINS = (
    r"github\.com|linkedin\.com|gitlab\.com|bitbucket\.org|"
    r"kaggle\.com|leetcode\.com|codeforces\.com|hackerrank\.com|"
    r"huggingface\.co|stackoverflow\.com|medium\.com|dev\.to|"
    r"hashnode\.dev|substack\.com|x\.com|twitter\.com|"
    r"scholar\.google\.com|orcid\.org|credly\.com|"
    r"npmjs\.com|pypi\.org|behance\.net|dribbble\.com"
)

SHORT_HANDLE_RE = re.compile(
    rf"\b(?:{SHORT_HANDLE_DOMAINS})/\S+", re.IGNORECASE
)

# Matches labeled valid links such as "**Portfolio:** [imtiaz.dev](https://...)" or "Kaggle: kaggle.com/user"
_ALL_PROFILE_LABELS = (
    r"GitHub|GitLab|Bitbucket|LinkedIn|Portfolio|Website|Live\s+Demo|"
    r"Kaggle|LeetCode|Codeforces|HackerRank|Stack\s+Overflow|"
    r"Google\s+Scholar|ORCID|Credly|Substack|Hashnode|Behance|Dribbble|"
    r"Medium|Blog|Hugging\s+Face|X/Twitter|Twitter|Dev\.to"
)

LABELED_VALID_LINK_RE = re.compile(
    rf"\b(?:{_ALL_PROFILE_LABELS})\b"
    r"\s*[*_`]*\s*[:\-–—]\s*[*_`]*\s*"
    rf"(?:\[[^\]]+\]\((?:https?://|mailto:|tel:)[^)\s]+\)|"
    rf"(?:{SHORT_HANDLE_DOMAINS})/\S+|"
    r"https?://[^\s)\]>\"']+)",
    re.IGNORECASE,
)

SECTION_NAMES_RE = re.compile(
    r"\b(?:summary|profile|experience|work\s+history|employment|projects|"
    r"personal\s+projects|side\s+projects|open\s+source|portfolio|"
    r"education|certifications|skills|technologies|tech\s+stack|core\s+stack|"
    r"core\s+competencies|tools(?:\s*(?:&|and)\s*systems)?|key\s+initiatives|"
    r"achievements|references)\b",
    re.IGNORECASE,
)

PROJECTS_SECTION_RE = re.compile(
    r"\b(?:projects|personal\s+projects|side\s+projects|selected\s+projects|"
    r"open\s+source|portfolio)\b",
    re.IGNORECASE,
)

EXPERIENCE_SECTION_RE = re.compile(
    r"\b(?:experience|employment|work\s+history)\b",
    re.IGNORECASE,
)

PRIVATE_PROJECT_RE = re.compile(
    r"\b(?:private|internal|nda|proprietary|closed[- ]source|confidential|client[- ]owned)\b",
    re.IGNORECASE,
)

OUTDATED_SECTION_RE = re.compile(
    r"^(?:career\s+objective|objective|references|declaration|"
    r"hobbies(?:\s*(?:&|and)\s*interests)?|interests|"
    r"personal\s+(?:details|information|profile))$",
    re.IGNORECASE,
)

# Under --profile general, an explicit References section is allowed for local corporate roles
GENERAL_OUTDATED_SECTION_RE = re.compile(
    r"^(?:career\s+objective|objective|declaration|"
    r"hobbies(?:\s*(?:&|and)\s*interests)?|interests|"
    r"personal\s+(?:details|information|profile))$",
    re.IGNORECASE,
)

OUTDATED_LINE_RE = re.compile(
    r"\b(?:references\s+available\s+upon\s+request|"
    r"i\s+hereby\s+declare|"
    r"marital\s+status\s*:|"
    r"father(?:'s)?\s+name\s*:|"
    r"mother(?:'s)?\s+name\s*:|"
    r"date\s+of\s+birth\s*:|"
    r"religion\s*:)\b",
    re.IGNORECASE,
)

SKILLS_SECTION_RE = re.compile(
    r"\b(?:skills|technologies|tech\s+stack|core\s+stack|tools|"
    r"competencies|proficiencies|expertise|languages)\b",
    re.IGNORECASE,
)

SKILL_RATING_RE = re.compile(
    r"(?:\b\d{2,3}%|[★☆⭐█▓░]{2,}|\b[1-5]/5\b|\b(?:[1-9]|10)/10\b)"
)

# Common Unicode emoji/pictograph ranges (intentionally allows ↗, •, –, —, ·)
EMOJI_RE = re.compile(r"[\U0001F300-\U0001FAFF\u2600-\u26FF\u2700-\u27BF]")

# Private Use Area icon glyphs (FontAwesome/PDF copy artifacts) & replacement char
STRAY_GLYPH_RE = re.compile(r"[\uE000-\uF8FF\uFFFD]")

# Leftover template placeholder links or empty Markdown links
PLACEHOLDER_LINK_RE = re.compile(
    r"(?:\b(?:example\.com|yoursite\.com|yourdomain\.com)\b|"
    r"(?:github\.com|linkedin\.com/in)/username\b|"
    r"\bemail@example\.com\b|"
    r"\]\(\s*#?\s*\))",
    re.IGNORECASE,
)

# Redirect wrappers, link shorteners, or tracking query params
REDIRECT_LINK_RE = re.compile(
    r"(?:https?://(?:www\.)?(?:google\.com/url\?|"
    r"l(?:m)?\.facebook\.com/|"
    r"[a-z0-9.-]*safelinks\.protection\.outlook\.com/|"
    r"bit\.ly/|tinyurl\.com/|t\.co/)|"
    r"[?&]utm_[a-z]+=)",
    re.IGNORECASE,
)

# Link-implying labels checked in headers, project/entry headings, and contact bars
UNLINKED_KEYWORD_RE = re.compile(
    r"\b(GitHub|GitLab|Bitbucket|LinkedIn|Portfolio|Website|Live\s+Demo|"
    r"Kaggle|LeetCode|Codeforces|HackerRank|Stack\s+Overflow|"
    r"Google\s+Scholar|ORCID|Credly|Substack|Hashnode|Behance|Dribbble)\b"
    r"(?!\.(?:com|io|dev|org|net|co)\b)"
    r"(?!\s+(?:Actions|Pages|Copilot|Enterprise|CLI|API|Apps|Packages|Workflows|"
    r"Runners?|Repos?|CI(?:/CD)?|Registry|Pipelines?)\b)",
    re.IGNORECASE,
)

# Context-sensitive labels checked only in the top header/contact bar (avoids false positives
# on project titles like "Personal Blog" or tech stacks like "Hugging Face, PyTorch")
UNLINKED_HEADER_KEYWORD_RE = re.compile(
    r"\b(Medium|Blog|Hugging\s+Face|X/Twitter|Twitter|Dev\.to)\b"
    r"(?!\.(?:com|io|dev|org|net|co)\b)"
    r"(?!-)",
    re.IGNORECASE,
)


@dataclass
class Issue:
    line: int
    severity: str  # "ERROR" | "WARN"
    rule: str
    message: str
    points: int
    excerpt: str


@dataclass
class EntryState:
    title: str = ""
    line: int = 0
    bullets: int = 0
    is_project_item: bool = False
    has_link: bool = False
    is_private: bool = False
    ignore: bool = False
    unlinked_anchor: bool = False


def strip_markdown(text: str) -> str:
    """Remove HTML comments, Markdown link targets, and inline emphasis."""
    text = HTML_COMMENT_RE.sub("", text)
    text = MD_LINK_RE.sub(r"\1", text)
    text = MD_STYLE_RE.sub("", text)
    return text.strip()


def inspect_redirect_url(uri: str) -> dict | None:
    """
    Detect redirect wrappers (google.com/url?q=..., Facebook, Outlook safelinks, shorteners)
    or utm_* tracking parameters and suggest the unwrapped canonical URL when possible.
    """
    if not REDIRECT_LINK_RE.search(uri):
        return None

    parsed = urlparse(uri)
    host = parsed.netloc.lower()
    qs = parse_qs(parsed.query, keep_blank_values=False)
    suggested: str | None = None
    reason = "redirect/shortener wrapper"

    if host.endswith("google.com") and parsed.path.startswith("/url"):
        target = (qs.get("q") or qs.get("url") or [None])[0]
        if target:
            suggested = unquote(target)
            reason = "Google Docs redirect wrapper"
    elif "safelinks.protection.outlook.com" in host:
        target = (qs.get("url") or [None])[0]
        if target:
            suggested = unquote(target)
            reason = "Outlook SafeLinks wrapper"
    elif host in ("l.facebook.com", "lm.facebook.com"):
        target = (qs.get("u") or [None])[0]
        if target:
            suggested = unquote(target)
            reason = "Facebook redirect wrapper"
    elif any(k.lower().startswith("utm_") for k in qs):
        clean_qs = {k: v for k, v in qs.items() if not k.lower().startswith("utm_")}
        suggested = urlunparse(parsed._replace(query=urlencode(clean_qs, doseq=True)))
        reason = "tracking query parameters (utm_*)"

    # Strip any remaining utm_* from unwrapped target too
    if suggested:
        sp = urlparse(suggested)
        sqs = parse_qs(sp.query, keep_blank_values=False)
        if any(k.lower().startswith("utm_") for k in sqs):
            clean_sqs = {k: v for k, v in sqs.items() if not k.lower().startswith("utm_")}
            suggested = urlunparse(sp._replace(query=urlencode(clean_sqs, doseq=True)))

    return {
        "raw": uri,
        "reason": reason,
        "suggested": suggested,
    }


def extract_pdf_links(filepath: Path) -> dict:
    """
    Extract clickable /URI hyperlinks from a PDF file and flag redirect wrappers.
    Uses pypdf/PyPDF2 when installed; otherwise falls back to pure-stdlib zlib + regex.
    """
    links: list[str] = []
    seen: set[str] = set()
    method = "stdlib-scan"

    def add_link(raw_uri: str) -> None:
        uri = raw_uri.strip()
        if uri and uri not in seen:
            seen.add(uri)
            links.append(uri)

    # Prefer pypdf / PyPDF2 if installed in the environment
    pdf_reader_cls = None
    for mod_name in ("pypdf", "PyPDF2"):
        try:
            mod = __import__(mod_name)
            pdf_reader_cls = getattr(mod, "PdfReader", None)
            if pdf_reader_cls is not None:
                method = mod_name
                break
        except Exception:
            continue

    extracted = False
    if pdf_reader_cls is not None:
        try:
            reader = pdf_reader_cls(str(filepath))
            for page in reader.pages:
                annots = page.get("/Annots") or []
                if hasattr(annots, "get_object"):
                    annots = annots.get_object()
                for ref in annots:
                    annot = ref.get_object() if hasattr(ref, "get_object") else ref
                    action = annot.get("/A") if isinstance(annot, dict) else None
                    if hasattr(action, "get_object"):
                        action = action.get_object()
                    if isinstance(action, dict) and "/URI" in action:
                        uri_val = action["/URI"]
                        if isinstance(uri_val, bytes):
                            uri_val = uri_val.decode("utf-8", errors="replace")
                        add_link(str(uri_val))
            extracted = True
        except Exception:
            method = "stdlib-scan-fallback"

    # Zero-dependency fallback: scan raw PDF bytes + FlateDecode streams for /URI entries
    if not extracted:
        raw_bytes = filepath.read_bytes()
        uri_paren_re = re.compile(rb"/URI\s*\(((?:\\.|[^\\)])+)\)")
        uri_hex_re = re.compile(rb"/URI\s*<([0-9A-Fa-f\s]+)>")
        stream_re = re.compile(rb"stream\r?\n(.*?)\r?\nendstream", re.DOTALL)

        def scan_blob(blob: bytes) -> None:
            for match in uri_paren_re.finditer(blob):
                unescaped = re.sub(rb"\\([()\\])", rb"\1", match.group(1))
                add_link(unescaped.decode("utf-8", errors="replace"))
            for match in uri_hex_re.finditer(blob):
                hex_clean = re.sub(rb"\s+", b"", match.group(1))
                try:
                    decoded = bytes.fromhex(hex_clean.decode("ascii"))
                    add_link(decoded.decode("utf-8", errors="replace"))
                except ValueError:
                    continue

        scan_blob(raw_bytes)
        for stream_match in stream_re.finditer(raw_bytes):
            chunk = stream_match.group(1)
            for wbits in (zlib.MAX_WBITS, -zlib.MAX_WBITS):
                try:
                    decompressed = zlib.decompress(chunk, wbits)
                    scan_blob(decompressed)
                    break
                except zlib.error:
                    continue

    redirect_warnings = [
        info for uri in links if (info := inspect_redirect_url(uri)) is not None
    ]

    return {
        "file": filepath.name,
        "method": method,
        "count": len(links),
        "links": links,
        "redirect_warnings": redirect_warnings,
    }


DOCX_MAX_XML_BYTES = 20 * 1024 * 1024  # 20 MB safety cap per XML member
_DOCX_FIELD_HYPERLINK_RE = re.compile(
    r'HYPERLINK\s+(?:\\[a-zA-Z]\s+(?:"[^"]*"|\S+)\s+)*"([^"]+)"',
    re.IGNORECASE,
)


def _local_tag(tag: str) -> str:
    return tag.rsplit("}", 1)[-1] if "}" in tag else tag


def _rel_target_xml_part(rels_path: str) -> str:
    """Map e.g. 'word/_rels/document.xml.rels' -> 'word/document.xml'."""
    parts = rels_path.split("/")
    if len(parts) >= 3 and parts[-2] == "_rels" and parts[-1].endswith(".rels"):
        return "/".join(parts[:-2] + [parts[-1][:-5]])
    return ""


def extract_docx_links(filepath: Path) -> dict:
    """
    Extract clickable hyperlinks from a .docx file using Python stdlib only
    (zipfile + xml.etree.ElementTree). Reads main body, headers, footers, footnotes,
    and comments via OpenXML relationships (.rels), <w:hyperlink>, DrawingML hlinkClick,
    and legacy Word HYPERLINK field codes, preserving visible anchor labels when present.
    """
    links: list[str] = []
    seen_links: set[str] = set()
    link_map: list[dict[str, str]] = []
    seen_pairs: set[tuple[str, str]] = set()
    method = "stdlib-docx-xml"

    def add_link(raw_uri: str, label: str = "", source: str = "") -> None:
        uri = raw_uri.strip()
        if not uri or uri.startswith("#"):
            return
        if uri not in seen_links:
            seen_links.add(uri)
            links.append(uri)
        clean_label = re.sub(r"\s+", " ", label).strip()
        pair_key = (uri, clean_label)
        if pair_key not in seen_pairs:
            seen_pairs.add(pair_key)
            entry: dict[str, str] = {"url": uri}
            if clean_label:
                entry["label"] = clean_label
            if source:
                entry["source"] = source
            link_map.append(entry)

    try:
        with zipfile.ZipFile(filepath, "r") as zf:
            names = set(zf.namelist())
            rels_files = sorted(
                n
                for n in names
                if n.startswith("word/_rels/") and n.endswith(".rels")
            )

            # 1. Read every hyperlink relationship from word/_rels/*.rels
            part_rels_maps: dict[str, dict[str, str]] = {}
            for rels_name in rels_files:
                info = zf.getinfo(rels_name)
                if info.file_size > DOCX_MAX_XML_BYTES:
                    continue
                try:
                    root = ET.fromstring(zf.read(rels_name))
                except ET.ParseError:
                    continue

                part_path = _rel_target_xml_part(rels_name)
                rid_to_url: dict[str, str] = {}
                for elem in root:
                    if _local_tag(elem.tag) != "Relationship":
                        continue
                    rel_type = elem.attrib.get("Type", "")
                    target_mode = elem.attrib.get("TargetMode", "")
                    target = elem.attrib.get("Target", "").strip()
                    rid = elem.attrib.get("Id", "").strip()
                    if (
                        rel_type.endswith("/hyperlink")
                        and target
                        and not target.startswith("#")
                        and (
                            target_mode.lower() == "external"
                            or re.match(r"^(?:https?://|mailto:|tel:|www\.)", target, re.IGNORECASE)
                        )
                    ):
                        if rid:
                            rid_to_url[rid] = target
                if rid_to_url:
                    part_rels_maps[part_path or rels_name] = rid_to_url

            # 2. Scan word/*.xml parts (document, headers, footers, footnotes, endnotes, comments)
            #    to capture visible text for <w:hyperlink>, DrawingML hlinkClick, and
            #    legacy HYPERLINK field codes.
            xml_parts = sorted(
                n
                for n in names
                if n.startswith("word/")
                and n.endswith(".xml")
                and "/_rels/" not in n
                and (
                    n == "word/document.xml"
                    or re.match(r"^word/(?:header|footer|footnotes|endnotes|comments)\d*\.xml$", n)
                )
            )

            matched_rids: dict[str, set[str]] = {}
            for part_path in xml_parts:
                info = zf.getinfo(part_path)
                if info.file_size > DOCX_MAX_XML_BYTES:
                    continue
                try:
                    root = ET.fromstring(zf.read(part_path))
                except ET.ParseError:
                    continue

                rid_to_url = part_rels_maps.get(part_path, {})
                used_rids = matched_rids.setdefault(part_path, set())

                # Walk elements for <w:hyperlink>, <a:hlinkClick>, and <w:fldSimple>
                for elem in root.iter():
                    tag = _local_tag(elem.tag)
                    if tag == "hyperlink":
                        rid = ""
                        for attr_k, attr_v in elem.attrib.items():
                            if _local_tag(attr_k) == "id":
                                rid = attr_v
                                break
                        if rid and rid in rid_to_url:
                            used_rids.add(rid)
                            text_chunks = [
                                t.text
                                for t in elem.iter()
                                if _local_tag(t.tag) == "t" and t.text
                            ]
                            add_link(rid_to_url[rid], "".join(text_chunks), part_path)
                    elif tag == "hlinkClick":
                        rid = ""
                        for attr_k, attr_v in elem.attrib.items():
                            if _local_tag(attr_k) == "id":
                                rid = attr_v
                                break
                        if rid and rid in rid_to_url:
                            used_rids.add(rid)
                            tooltip = elem.attrib.get("tooltip", "")
                            add_link(rid_to_url[rid], tooltip, part_path)
                    elif tag == "fldSimple":
                        instr = ""
                        for attr_k, attr_v in elem.attrib.items():
                            if _local_tag(attr_k) == "instr":
                                instr = attr_v
                                break
                        m = _DOCX_FIELD_HYPERLINK_RE.search(instr)
                        if m:
                            text_chunks = [
                                t.text
                                for t in elem.iter()
                                if _local_tag(t.tag) == "t" and t.text
                            ]
                            add_link(m.group(1), "".join(text_chunks), part_path)

                # Handle multi-run complex fields: fldChar begin -> instrText HYPERLINK -> separate -> text -> end
                in_field = False
                in_display = False
                instr_buf: list[str] = []
                disp_buf: list[str] = []
                for elem in root.iter():
                    tag = _local_tag(elem.tag)
                    if tag == "fldChar":
                        fld_type = ""
                        for attr_k, attr_v in elem.attrib.items():
                            if _local_tag(attr_k) == "fldCharType":
                                fld_type = attr_v.lower()
                                break
                        if fld_type == "begin":
                            in_field = True
                            in_display = False
                            instr_buf = []
                            disp_buf = []
                        elif fld_type == "separate" and in_field:
                            in_display = True
                        elif fld_type == "end" and in_field:
                            m = _DOCX_FIELD_HYPERLINK_RE.search("".join(instr_buf))
                            if m:
                                add_link(m.group(1), "".join(disp_buf), part_path)
                            in_field = False
                            in_display = False
                            instr_buf = []
                            disp_buf = []
                    elif tag == "instrText" and in_field and not in_display and elem.text:
                        instr_buf.append(elem.text)
                    elif tag == "t" and in_field and in_display and elem.text:
                        disp_buf.append(elem.text)

            # 3. Include any remaining external hyperlink relationships not matched above
            for part_path, rid_to_url in part_rels_maps.items():
                used = matched_rids.get(part_path, set())
                for rid, url in rid_to_url.items():
                    if rid not in used:
                        add_link(url, "", part_path)
    except zipfile.BadZipFile:
        return {
            "file": filepath.name,
            "method": method,
            "count": 0,
            "links": [],
            "link_map": [],
            "redirect_warnings": [],
            "error": "Not a valid .docx archive (corrupted file, password-protected, or legacy .doc format).",
        }

    redirect_warnings = [
        info for uri in links if (info := inspect_redirect_url(uri)) is not None
    ]

    return {
        "file": filepath.name,
        "method": method,
        "count": len(links),
        "links": links,
        "link_map": link_map,
        "redirect_warnings": redirect_warnings,
    }


def _is_projects_section(section_name: str) -> bool:
    return bool(
        PROJECTS_SECTION_RE.search(section_name)
        and not EXPERIENCE_SECTION_RE.search(section_name)
    )


def _flush_entry(
    entry: EntryState,
    max_bullets_per_role: int,
    issues: list[Issue],
    profile: str = "engineering",
) -> None:
    if entry.bullets > max_bullets_per_role:
        issues.append(
            Issue(
                line=entry.line,
                severity="WARN",
                rule="bullet-overload",
                message=(
                    f"'{entry.title}' has {entry.bullets} bullets "
                    f"(target <= {max_bullets_per_role})"
                ),
                points=5,
                excerpt=entry.title[:90],
            )
        )
    if (
        profile == "engineering"
        and entry.is_project_item
        and not entry.ignore
        and not entry.has_link
        and not entry.is_private
        and not entry.unlinked_anchor
    ):
        issues.append(
            Issue(
                line=entry.line,
                severity="WARN",
                rule="unlinked-project",
                message=(
                    f"Project '{entry.title}' has no URL: "
                    "add a live/repo link or mark as Private/NDA"
                ),
                points=4,
                excerpt=entry.title[:90],
            )
        )


def lint_resume(
    content: str,
    max_words: int = 24,
    warn_words: int = 20,
    max_bullets_per_role: int = 6,
    max_total_words: int = 750,
    allowed_words: set[str] | None = None,
    profile: str = "engineering",
) -> dict:
    if profile not in ("engineering", "general"):
        raise ValueError(f"Unsupported profile: {profile!r} (expected 'engineering' or 'general')")

    issues: list[Issue] = []
    opening_verbs: Counter[str] = Counter()
    bullet_count = 0
    bullet_em_dashes = 0
    total_words = 0

    exempt = {w.strip().lower() for w in (allowed_words or set()) if w.strip()}
    active_banned = tuple(w for w in BANNED_WORDS if w not in exempt)
    banned_re = (
        re.compile(
            r"\b(?:" + "|".join(re.escape(w) for w in active_banned) + r")\b",
            re.IGNORECASE,
        )
        if active_banned
        else None
    )

    general_fluff_re = None
    if profile == "general":
        active_fluff = tuple(p for p in GENERAL_FLUFF_PHRASES if p not in exempt)
        if active_fluff:
            general_fluff_re = re.compile(
                r"\b(?:" + "|".join(re.escape(p) for p in active_fluff) + r")\b",
                re.IGNORECASE,
            )

    outdated_section_re = (
        GENERAL_OUTDATED_SECTION_RE if profile == "general" else OUTDATED_SECTION_RE
    )

    in_header = True
    current_section = ""
    entry = EntryState()
    bold_leadin_lines: list[int] = []

    for idx, raw_line in enumerate(content.splitlines(), start=1):
        ignore_line = bool(SLOP_IGNORE_RE.search(raw_line))
        raw_no_comment = HTML_COMMENT_RE.sub("", raw_line)
        clean_line = strip_markdown(raw_no_comment)
        if not clean_line:
            continue

        # Count total visible words
        visible_text = re.sub(r"^(?:#{1,6}|[-*•])\s+", "", clean_line)
        total_words += len(visible_text.split())

        # Track section & role/project headings
        heading_match = HEADING_RE.match(raw_no_comment.strip())
        bullet_match = BULLET_PREFIX_RE.match(raw_no_comment)
        in_skills = bool(SKILLS_SECTION_RE.search(current_section))
        in_projects = _is_projects_section(current_section)
        is_bold_entry_header = False
        is_section_heading = False

        if heading_match:
            level = len(heading_match.group(1))
            heading_text = strip_markdown(heading_match.group(2)).strip()
            heading_plain = EMOJI_RE.sub("", heading_text).strip()

            _flush_entry(entry, max_bullets_per_role, issues, profile=profile)

            if level == 2 or (level == 1 and SECTION_NAMES_RE.search(heading_plain)):
                in_header = False
                is_section_heading = True
                current_section = heading_plain
                in_skills = bool(SKILLS_SECTION_RE.search(current_section))
                in_projects = _is_projects_section(current_section)
                entry = EntryState(title=heading_plain, line=idx, ignore=ignore_line)
            elif level == 1:
                entry = EntryState(title=heading_plain, line=idx, ignore=ignore_line)
            else:
                in_header = False
                entry = EntryState(
                    title=heading_plain,
                    line=idx,
                    is_project_item=in_projects,
                    ignore=ignore_line,
                )

            if not ignore_line and outdated_section_re.match(heading_plain):
                section_label = (
                    "outdated" if profile == "general" else "outdated/non-engineering"
                )
                issues.append(
                    Issue(
                        line=idx,
                        severity="ERROR",
                        rule="outdated-section",
                        message=f"Remove {section_label} section: '{heading_plain}'",
                        points=8,
                        excerpt=clean_line[:90],
                    )
                )
        elif (
            not bullet_match
            and not in_skills
            and not in_header
            and BOLD_ENTRY_HEADER_RE.match(raw_no_comment.strip())
        ):
            is_bold_entry_header = True
            _flush_entry(entry, max_bullets_per_role, issues, profile=profile)
            entry = EntryState(
                title=clean_line[:80],
                line=idx,
                is_project_item=in_projects,
                ignore=ignore_line,
            )

        # Track whether the active project entry contains a URL or Private/NDA marker
        if entry.is_project_item:
            if (
                MD_VALID_LINK_RE.search(raw_no_comment)
                or SHORT_HANDLE_RE.search(raw_no_comment)
                or RAW_URL_RE.search(raw_no_comment)
            ):
                entry.has_link = True
            if PRIVATE_PROJECT_RE.search(clean_line):
                entry.is_private = True

        if ignore_line:
            continue

        # Check outdated personal/declaration boilerplate lines
        outdated_line = OUTDATED_LINE_RE.search(clean_line)
        if outdated_line:
            issues.append(
                Issue(
                    line=idx,
                    severity="ERROR",
                    rule="outdated-section",
                    message=f"Remove outdated resume boilerplate: '{outdated_line.group(0)}'",
                    points=8,
                    excerpt=clean_line[:90],
                )
            )

        # Check stray Private Use Area / broken PDF icon glyphs
        if STRAY_GLYPH_RE.search(raw_no_comment):
            issues.append(
                Issue(
                    line=idx,
                    severity="ERROR",
                    rule="stray-glyph",
                    message="Broken icon glyph or replacement character detected (PDF copy artifact)",
                    points=6,
                    excerpt=clean_line[:90],
                )
            )

        # Check emoji / decorative icon clutter
        if EMOJI_RE.search(raw_no_comment):
            issues.append(
                Issue(
                    line=idx,
                    severity="ERROR",
                    rule="emoji-usage",
                    message="Emoji or decorative icon detected (breaks ATS & looks templated)",
                    points=8,
                    excerpt=clean_line[:90],
                )
            )

        # Check leftover template placeholder URLs or empty links
        placeholder = PLACEHOLDER_LINK_RE.search(raw_no_comment)
        if placeholder:
            issues.append(
                Issue(
                    line=idx,
                    severity="ERROR",
                    rule="placeholder-link",
                    message=f"Template placeholder or empty link detected: '{placeholder.group(0)}'",
                    points=10,
                    excerpt=clean_line[:90],
                )
            )

        # Check redirect wrappers & tracking query params inside any URL on the line
        for url_match in RAW_URL_RE.finditer(raw_no_comment):
            redirect_info = inspect_redirect_url(url_match.group(0))
            if redirect_info:
                hint = (
                    f" -> use '{redirect_info['suggested']}'"
                    if redirect_info["suggested"]
                    else ""
                )
                issues.append(
                    Issue(
                        line=idx,
                        severity="ERROR",
                        rule="redirect-link",
                        message=f"Redirect/tracking URL ({redirect_info['reason']}){hint}",
                        points=8,
                        excerpt=url_match.group(0)[:90],
                    )
                )

        # Check unlinked anchors (strip labeled valid links first to avoid false positives)
        unlinked_text = LABELED_VALID_LINK_RE.sub("", raw_no_comment)
        unlinked_text = MD_VALID_LINK_RE.sub("", unlinked_text)
        unlinked_text = SHORT_HANDLE_RE.sub("", unlinked_text)
        unlinked_text = RAW_URL_RE.sub("", unlinked_text)
        if "↗" in unlinked_text:
            if idx == entry.line:
                entry.unlinked_anchor = True
            issues.append(
                Issue(
                    line=idx,
                    severity="ERROR",
                    rule="unlinked-anchor",
                    message="External-link arrow '↗' found without a clickable Markdown URL",
                    points=8,
                    excerpt=clean_line[:90],
                )
            )
        elif not is_section_heading:
            is_link_context = (
                in_header
                or bool(heading_match)
                or is_bold_entry_header
                or any(sep in clean_line for sep in ("|", "·", "•"))
            )
            if is_link_context and not bullet_match:
                patterns = (
                    (UNLINKED_KEYWORD_RE, UNLINKED_HEADER_KEYWORD_RE)
                    if in_header
                    else (UNLINKED_KEYWORD_RE,)
                )
                seen_unlinked: set[str] = set()
                for pattern in patterns:
                    for unlinked_kw in pattern.finditer(unlinked_text):
                        label = unlinked_kw.group(1)
                        key = label.lower()
                        if key in seen_unlinked:
                            continue
                        seen_unlinked.add(key)
                        if idx == entry.line:
                            entry.unlinked_anchor = True
                        issues.append(
                            Issue(
                                line=idx,
                                severity="ERROR",
                                rule="unlinked-anchor",
                                message=(
                                    f"Unlinked anchor label '{label}': "
                                    "add a clickable Markdown URL or short handle"
                                ),
                                points=8,
                                excerpt=clean_line[:90],
                            )
                        )

        # Check raw bare URLs exposed in visible text
        raw_url = RAW_URL_RE.search(clean_line)
        if raw_url:
            issues.append(
                Issue(
                    line=idx,
                    severity="WARN",
                    rule="raw-url",
                    message=(
                        f"Raw URL in visible text ('{raw_url.group(0)[:45]}'): "
                        "use anchor text or short handle"
                    ),
                    points=4,
                    excerpt=clean_line[:90],
                )
            )

        # Check skill progress bars / self-ratings inside Skills section
        if in_skills and not heading_match:
            rating = SKILL_RATING_RE.search(clean_line)
            if rating:
                issues.append(
                    Issue(
                        line=idx,
                        severity="WARN",
                        rule="skill-rating-slop",
                        message=f"Subjective skill rating/bar detected: '{rating.group(0)}'",
                        points=5,
                        excerpt=clean_line[:90],
                    )
                )

        # Check banned AI words across the entire document (single pre-compiled regex)
        if banned_re is not None:
            seen_banned: set[str] = set()
            for match in banned_re.finditer(clean_line):
                word = match.group(0).lower()
                if word not in seen_banned:
                    seen_banned.add(word)
                    issues.append(
                        Issue(
                            line=idx,
                            severity="ERROR",
                            rule="banned-word",
                            message=f"AI cliché detected: '{word}'",
                            points=10,
                            excerpt=clean_line[:90],
                        )
                    )

        # Check non-tech corporate filler (active ONLY when --profile general)
        if general_fluff_re is not None:
            seen_fluff: set[str] = set()
            for match in general_fluff_re.finditer(clean_line):
                phrase = match.group(0).lower()
                if phrase not in seen_fluff:
                    seen_fluff.add(phrase)
                    issues.append(
                        Issue(
                            line=idx,
                            severity="ERROR",
                            rule="general-fluff",
                            message=f"Generic corporate filler detected: '{phrase}'",
                            points=6,
                            excerpt=clean_line[:90],
                        )
                    )

        # Check Rule-of-Three abstract chains
        triad = RULE_OF_THREE_RE.search(clean_line)
        if triad:
            issues.append(
                Issue(
                    line=idx,
                    severity="WARN",
                    rule="rule-of-three",
                    message=f"Abstract 'Rule of Three' chain: '{triad.group(0)}'",
                    points=5,
                    excerpt=clean_line[:90],
                )
            )

        # Bullet-specific checks
        if not bullet_match:
            continue

        bullet_count += 1
        if not in_skills:
            entry.bullets += 1

        # Bold lead-in bullet formatting check (outside Skills section)
        has_bold_leadin = bool(not in_skills and BOLD_LEADIN_RE.match(raw_no_comment))
        if has_bold_leadin:
            bold_leadin_lines.append(idx)

        bullet_text = strip_markdown(bullet_match.group(1))
        words = bullet_text.split()

        # Check passive opener even if hidden behind a bold "Label:" prefix
        effective_bullet = (
            re.sub(r"^[^:]{2,45}:\s+", "", bullet_text)
            if has_bold_leadin
            else bullet_text
        )

        # Passive / weak bullet opener
        passive = PASSIVE_OPENER_RE.search(effective_bullet)
        if passive:
            issues.append(
                Issue(
                    line=idx,
                    severity="ERROR",
                    rule="passive-opener",
                    message=f"Weak passive opener detected: '{passive.group(0)}'",
                    points=6,
                    excerpt=bullet_text[:90],
                )
            )

        # Gerund tail trap
        gerund = GERUND_TAIL_RE.search(bullet_text)
        if gerund:
            issues.append(
                Issue(
                    line=idx,
                    severity="ERROR",
                    rule="gerund-tail",
                    message=f"Trailing gerund clause detected: '{gerund.group(0).strip()}'",
                    points=10,
                    excerpt=bullet_text[:90],
                )
            )

        # Bullet length cap
        if len(words) > max_words:
            issues.append(
                Issue(
                    line=idx,
                    severity="ERROR",
                    rule="bullet-too-long",
                    message=f"Bullet has {len(words)} words (hard cap: {max_words})",
                    points=6,
                    excerpt=bullet_text[:90],
                )
            )
        elif len(words) > warn_words:
            issues.append(
                Issue(
                    line=idx,
                    severity="WARN",
                    rule="bullet-long",
                    message=f"Bullet has {len(words)} words (target <= {warn_words})",
                    points=2,
                    excerpt=bullet_text[:90],
                )
            )

        # Track opening verb repetition (outside Skills)
        if words and not in_skills:
            first_word = re.sub(r"[^a-zA-Z]", "", words[0]).lower()
            if first_word:
                opening_verbs[first_word] += 1

        # Track em-dash usage inside bullet bodies
        if "—" in bullet_text:
            bullet_em_dashes += 1

    # Flush final role/project entry checks
    _flush_entry(entry, max_bullets_per_role, issues, profile=profile)

    # Flag bold lead-in colon spam (2+ bullets outside Skills is a classic AI fingerprint)
    if len(bold_leadin_lines) >= 2:
        line_str = ", ".join(str(n) for n in bold_leadin_lines[:6])
        if len(bold_leadin_lines) > 6:
            line_str += ", ..."
        issues.append(
            Issue(
                line=bold_leadin_lines[0],
                severity="ERROR",
                rule="bold-leadin-spam",
                message=(
                    f"AI formatting pattern: bold 'Label:' prefix on {len(bold_leadin_lines)} "
                    f"bullets outside Skills (lines {line_str})"
                ),
                points=10,
                excerpt="(structural/formatting)",
            )
        )
    elif len(bold_leadin_lines) == 1:
        issues.append(
            Issue(
                line=bold_leadin_lines[0],
                severity="WARN",
                rule="bold-leadin",
                message="Avoid bold 'Label:' prefix on experience/project bullets",
                points=3,
                excerpt="(structural/formatting)",
            )
        )

    # Flag total resume length (1-page density check)
    if total_words > max_total_words:
        issues.append(
            Issue(
                line=0,
                severity="WARN",
                rule="resume-too-long",
                message=(
                    f"Total length is {total_words} words (target <= {max_total_words} "
                    f"for a tight 1-page resume; pass --max-total-words for 2-page)"
                ),
                points=4,
                excerpt="(document-level)",
            )
        )

    # Flag repeated opening verbs (3+ times)
    for verb, count in opening_verbs.items():
        if count >= 3:
            issues.append(
                Issue(
                    line=0,
                    severity="WARN",
                    rule="repeated-verb",
                    message=f"Opening verb '{verb}' repeated {count} times across bullets",
                    points=4,
                    excerpt="(document-level)",
                )
            )

    # Flag excessive em-dashes inside bullets
    if bullet_em_dashes >= 2:
        issues.append(
            Issue(
                line=0,
                severity="WARN",
                rule="em-dash-overuse",
                message=f"Em-dash ('—') used inside {bullet_em_dashes} bullets",
                points=3,
                excerpt="(document-level)",
            )
        )

    raw_score = sum(i.points for i in issues)
    slop_score = min(100, raw_score)
    error_count = sum(1 for i in issues if i.severity == "ERROR")
    warn_count = sum(1 for i in issues if i.severity == "WARN")

    if slop_score == 0:
        verdict = "CLEAN"
    elif slop_score <= 15 and error_count == 0:
        verdict = "MOSTLY CLEAN"
    elif slop_score <= 35:
        verdict = "NEEDS POLISH"
    else:
        verdict = "AI SLOP DETECTED"

    return {
        "profile": profile,
        "slop_score": slop_score,
        "verdict": verdict,
        "total_words": total_words,
        "bullets_checked": bullet_count,
        "errors": error_count,
        "warnings": warn_count,
        "issues": [asdict(i) for i in issues],
    }


def print_human_report(report: dict, filepath: Path) -> None:
    profile = report.get("profile", "engineering")
    suffix = f" [profile: {profile}]" if profile != "engineering" else ""
    print(f"\nResume De-Slopper Report - {filepath.name}{suffix}")
    print("=" * 60)
    print(f"Slop Score : {report['slop_score']}/100  [{report['verdict']}]")
    print(
        f"Checked    : {report['total_words']} words | {report['bullets_checked']} bullets | "
        f"{report['errors']} errors | {report['warnings']} warnings"
    )
    print("-" * 60)

    if not report["issues"]:
        print("No AI-slop, structural, or link-integrity issues detected. Ready to ship.")
        return

    for item in report["issues"]:
        loc = f"Line {item['line']:>3}" if item["line"] > 0 else "Global  "
        print(f"[{item['severity']:<5}] {loc} | {item['rule']:<18} | {item['message']}")
        if item["excerpt"] not in ("(document-level)", "(structural/formatting)"):
            print(f"        -> {item['excerpt']}")


def print_pdf_links_report(result: dict) -> None:
    print(f"\nPDF Hyperlink Inventory - {result['file']} ({result['method']})")
    print("=" * 60)
    print(f"Found {result['count']} clickable URI link(s):")
    if not result["links"]:
        print(
            "  (none found - if the PDF has visible links, install 'pypdf' "
            "or ask the user to paste URLs)"
        )
        return
    for i, uri in enumerate(result["links"], start=1):
        print(f"  {i}. {uri}")

    if result["redirect_warnings"]:
        print("\nRedirect / Tracking URLs Detected:")
        for w in result["redirect_warnings"]:
            print(f"  [WARN] {w['reason']}: {w['raw']}")
            if w["suggested"]:
                print(f"         -> Clean URL: {w['suggested']}")


def print_docx_links_report(result: dict) -> None:
    print(f"\nDOCX Hyperlink Inventory - {result['file']} ({result['method']})")
    print("=" * 60)
    if result.get("error"):
        print(f"  [ERROR] {result['error']}")
        return
    print(f"Found {result['count']} clickable link(s):")
    if not result["links"]:
        print("  (none found)")
        return
    link_map = result.get("link_map") or []
    if link_map:
        for i, item in enumerate(link_map, start=1):
            label = item.get("label")
            url = item["url"]
            if label and label != url:
                print(f"  {i}. [{label}] -> {url}")
            else:
                print(f"  {i}. {url}")
    else:
        for i, uri in enumerate(result["links"], start=1):
            print(f"  {i}. {uri}")

    if result["redirect_warnings"]:
        print("\nRedirect / Tracking URLs Detected:")
        for w in result["redirect_warnings"]:
            print(f"  [WARN] {w['reason']}: {w['raw']}")
            if w["suggested"]:
                print(f"         -> Clean URL: {w['suggested']}")


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Lint a Markdown/text resume for AI-slop, structure, and link integrity, "
        "or extract clickable hyperlinks from a PDF or DOCX file."
    )
    parser.add_argument("file", type=Path, help="Path to resume (.md, .txt, .pdf, or .docx)")
    parser.add_argument(
        "--profile",
        choices=("engineering", "general"),
        default="engineering",
        help="Linting profile: 'engineering' (default) or 'general' for non-tech roles "
        "(HR, Admin, Accounts, Finance, Marketing, Sales, Operations)",
    )
    parser.add_argument(
        "--extract-links",
        action="store_true",
        help="Extract clickable hyperlinks from a PDF or DOCX file instead of linting text",
    )
    parser.add_argument(
        "--extract-pdf-links",
        action="store_true",
        help="Alias for --extract-links on PDF files (kept for backwards compatibility)",
    )
    parser.add_argument(
        "--max-words", type=int, default=24, help="Hard word cap per bullet (default: 24)"
    )
    parser.add_argument(
        "--max-bullets-per-role",
        type=int,
        default=6,
        help="Max bullets per role/project before warning (default: 6)",
    )
    parser.add_argument(
        "--max-total-words",
        type=int,
        default=750,
        help="Target max total word count before warning (default: 750; use 1100 for 2-page)",
    )
    parser.add_argument(
        "--allow",
        type=str,
        default="",
        help="Comma-separated words or phrases to exempt from banned/fluff lists (e.g. deterministic,robust)",
    )
    parser.add_argument(
        "--strict",
        action="store_true",
        help="Exit with code 1 if any ERROR is found",
    )
    parser.add_argument(
        "--json", action="store_true", help="Output report as JSON"
    )
    args = parser.parse_args()

    if not args.file.is_file():
        print(f"Error: File not found: {args.file}", file=sys.stderr)
        return 2

    suffix = args.file.suffix.lower()
    if suffix == ".docx":
        docx_result = extract_docx_links(args.file)
        if args.json:
            print(json.dumps(docx_result, indent=2))
        else:
            print_docx_links_report(docx_result)
        return 2 if docx_result.get("error") else 0

    if args.extract_links or args.extract_pdf_links or suffix == ".pdf":
        pdf_result = extract_pdf_links(args.file)
        if args.json:
            print(json.dumps(pdf_result, indent=2))
        else:
            print_pdf_links_report(pdf_result)
        return 0

    content = args.file.read_text(encoding="utf-8")
    allowed = {w.strip().lower() for w in args.allow.split(",") if w.strip()}
    report = lint_resume(
        content,
        max_words=args.max_words,
        max_bullets_per_role=args.max_bullets_per_role,
        max_total_words=args.max_total_words,
        allowed_words=allowed,
        profile=args.profile,
    )

    if args.json:
        print(json.dumps(report, indent=2))
    else:
        print_human_report(report, args.file)

    if args.strict and report["errors"] > 0:
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())