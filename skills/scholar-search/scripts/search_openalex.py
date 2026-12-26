#!/usr/bin/env python3
"""Search academic works through the OpenAlex REST API.

Prints the exact OpenAlex filters, then a Markdown table of works. Names of
venues, authors, institutions and subjects are resolved to OpenAlex IDs first.
Only an exact name match is accepted; anything else stops with a candidate list,
because the API's best hit for an abbreviation is often a different entity.

Examples:
    search_openalex.py "\"decision scaling\" AND climate" --year 2015-2026
    search_openalex.py "drought" --venue "Water Resources Research" --sort cited
    search_openalex.py --subject fields/23 --type review --citations ">50" --oa
    search_openalex.py --doi 10.1002/wat2.1747 --doi dois.txt --abstracts

Standard library only.
env vars: OPENALEX_API_KEY (optional; sent as a bearer header, never in a URL)
Exit status: 0 done, 1 API or network error, 2 usage error, 3 name not resolved.
"""
from __future__ import annotations

import argparse
import html
import json
import os
import re
import sys
import time
import unicodedata
import urllib.error
import urllib.parse
import urllib.request
from datetime import date
from pathlib import Path

API = "https://api.openalex.org"
USER_AGENT = "scholar-search/0.1 (research literature search; Python urllib)"
SELECT = ("id,doi,display_name,publication_year,cited_by_count,primary_location,"
          "best_oa_location,authorships,open_access,is_retracted,abstract_inverted_index")
EXPORT_SELECT = ",type,biblio"
MAX_LIMIT = 100  # the API's per_page maximum
CROSSREF = "https://api.crossref.org/works/"
SEMANTIC_SCHOLAR = "https://api.semanticscholar.org/graph/v1/paper/DOI:"
MIN_ABSTRACT = 200  # characters; a shorter text is usually a teaser
MAX_WAIT = 20    # longest Retry-After, in seconds, worth waiting for
SORTS = {
    "relevance": "relevance_score:desc",
    "cited": "cited_by_count:desc",
    "newest": "publication_date:desc",
}
SUBJECT_LEVELS = ("topics", "subfields", "fields", "domains")
EXTERNAL_IDS = {  # kind -> (pattern, namespace) for identifiers OpenAlex can look up
    "sources": (r"\d{4}-\d{3}[\dXx]", "issn"),
    "authors": (r"\d{4}-\d{4}-\d{4}-\d{3}[\dXx]", "orcid"),
    "institutions": (r"0[a-z0-9]{8}", "ror"),
}
ID_LETTERS = {"sources": "S", "authors": "A", "institutions": "I", "topics": "T"}


class ApiError(Exception):
    """An API refused a request or could not be reached."""

    def __init__(self, message: str, status: int | None = None) -> None:
        super().__init__(message)
        self.status = status


class Unresolved(Exception):
    """A name did not match exactly one OpenAlex entity."""


# --- API -------------------------------------------------------------------

def build_url(path: str, params: dict | None = None) -> str:
    query = urllib.parse.urlencode(params or {}, safe=":,|*", quote_via=urllib.parse.quote)
    return f"{API}{path}" + (f"?{query}" if query else "")


def get_json(url: str) -> dict:
    request = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    openalex = url.startswith(API + "/")
    key = os.environ.get("OPENALEX_API_KEY", "").strip() if openalex else ""
    if key:
        # Unredirected, so the key is never forwarded to another host.
        request.add_unredirected_header("Authorization", f"Bearer {key}")
    for attempt in range(3):
        try:
            with urllib.request.urlopen(request, timeout=40) as response:
                return json.load(response)
        except urllib.error.HTTPError as exc:
            body = exc.read().decode("utf-8", "replace")
            try:
                message = json.loads(body).get("message") or body
            except (ValueError, AttributeError):
                message = body[:300]
            if exc.code == 429 or exc.code >= 500:
                retry_after = exc.headers.get("Retry-After", "")
                wait = int(retry_after) if retry_after.isdigit() else 2 ** attempt
                if attempt < 2 and wait <= MAX_WAIT:
                    time.sleep(wait)
                    continue
            if exc.code == 429 and openalex and not key:
                message += " (OPENALEX_API_KEY is not set; keyless calls share a small daily budget)"
            raise ApiError(f"HTTP {exc.code}: {message}", exc.code) from exc
        except (urllib.error.URLError, TimeoutError) as exc:
            if attempt < 2:
                time.sleep(2 ** attempt)
                continue
            raise ApiError(f"cannot reach {urllib.parse.urlsplit(url).netloc}: {getattr(exc, 'reason', exc)}") from exc
    raise AssertionError("unreachable")


# --- Name resolution -------------------------------------------------------

def short_id(entity: dict) -> str:
    """'S204847658' for most entities; 'fields/23' style for subject levels above topic."""
    return re.sub(r"^https://openalex\.org/", "", entity["id"])


def normalize(name: str) -> str:
    """Fold case, accents, punctuation, and a trailing qualifier such as '(Print)'."""
    name = re.sub(r"\s*\([^)]*\)\s*$", "", name)
    name = unicodedata.normalize("NFKD", name.casefold().replace("&", " and "))
    name = "".join(c for c in name if not unicodedata.combining(c))
    return " ".join(re.sub(r"[^\w\s]", " ", name).split()).removeprefix("the ")


def describe(entity: dict) -> str:
    details = [entity.get("type"), entity.get("issn_l"), entity.get("host_organization_name")]
    places = entity.get("last_known_institutions") or []
    details.append(places[0].get("display_name") if places else None)
    details.append(entity.get("country_code"))
    details.append(f"{entity.get('works_count') or 0:,} works")
    return f"{short_id(entity)} — {entity['display_name']} ({'; '.join(d for d in details if d)})"


def find_by_id(kind: str, value: str) -> dict | None:
    """Look up an OpenAlex ID, or an ISSN, ORCID or ROR; None when value is a name."""
    value = re.sub(r"^https?://(api\.)?(openalex\.org|orcid\.org|ror\.org)/", "", value.strip())
    if kind == "subjects":
        match = re.fullmatch(r"(?:topics/)?([Tt]\d+)|((?:subfields|fields|domains)/\d+)", value)
        if not match:
            return None
        return get_json(build_url(f"/topics/{match[1].upper()}" if match[1] else f"/{match[2]}"))
    value = value.removeprefix(f"{kind}/")
    if re.fullmatch(rf"{ID_LETTERS[kind]}\d+", value, re.IGNORECASE):
        return get_json(build_url(f"/{kind}/{value.upper()}"))
    pattern, namespace = EXTERNAL_IDS[kind]
    if re.fullmatch(pattern, value):
        return get_json(build_url(f"/{kind}/{namespace}:{value}"))
    return None


def resolve(kind: str, name: str) -> tuple[dict, list[dict]]:
    """Return the entity called `name` and the other near matches."""
    entity = find_by_id(kind, name)
    if entity:
        return entity, []
    paths = SUBJECT_LEVELS if kind == "subjects" else (kind,)
    hits = [hit for path in paths
            for hit in get_json(build_url(f"/{path}", {"search": name, "per_page": 8}))["results"]]
    wanted = normalize(name)
    exact = [h for h in hits if normalize(h["display_name"]) == wanted]
    if not exact:
        exact = [h for h in hits if wanted in {
            normalize(alias)
            for field in ("alternate_titles", "display_name_acronyms", "display_name_alternatives")
            for alias in h.get(field) or []}]
    if len(exact) == 1:
        return exact[0], [h for h in hits if h is not exact[0]]
    label = {"sources": "venue"}.get(kind, kind.removesuffix("s"))
    if not hits:
        raise Unresolved(f'No OpenAlex {label} matches "{name}". Try the full, unabbreviated name.')
    reason = f"matches {len(exact)} entities exactly" if exact else "has no exact match"
    listing = "\n".join(f"- {describe(h)}" for h in (exact or hits))
    raise Unresolved(f'{label.capitalize()} "{name}" {reason}. Rerun with an ID if one is right:\n{listing}')


# --- Filters ---------------------------------------------------------------

def range_filter(field: str, text: str, bare_is_minimum: bool = False) -> str:
    """Translate 2024, 2020-2026, 2020-, >2021, >=2021, <2000 or <=2000 to a filter.

    The API rejects >= and <=, so those become strict comparisons.
    """
    spec = text.replace(" ", "")
    if match := re.fullmatch(r"(\d+)-(\d+)", spec):
        low, high = int(match[1]), int(match[2])
        if low > high:
            raise ValueError(f"range {text!r} runs backwards")
        return f"{field}:{low}-{high}"
    if match := re.fullmatch(r"(\d+)-", spec):
        return f"{field}:>{int(match[1]) - 1}"
    if match := re.fullmatch(r"(>=|<=|>|<)(\d+)", spec):
        number = int(match[2]) + {">=": -1, "<=": 1}.get(match[1], 0)
        return f"{field}:{match[1][0]}{number}"
    if spec.isdigit():
        return f"{field}:>{int(spec) - 1}" if bare_is_minimum else f"{field}:{spec}"
    raise ValueError(f"cannot read {text!r}; use 2024, 2020-2026, 2020-, \">2021\" or \"<=2000\"")


def clean_query(query: str) -> str:
    """Make free text safe as a filter value, where comma, | and a leading ! are syntax."""
    query = " ".join(query.replace(",", " ").split())
    if query.count('"') % 2:
        raise ValueError("the query has an unclosed double quote")
    if "|" in query or query.startswith("!"):
        raise ValueError("use OR and NOT in the query, not | or !")
    return query


def read_dois(values: list[str]) -> list[str]:
    """Collect DOIs from arguments that are DOIs, doi.org URLs, or files with one per line."""
    dois = []
    for value in values:
        path = Path(value)
        lines = path.read_text(encoding="utf-8-sig").splitlines() if path.is_file() else [value]
        for line in lines:
            text = line.strip()
            if not text or text.startswith("#"):
                continue
            doi = re.sub(r"^(https?://(dx\.)?doi\.org/|doi:\s*)", "", text, flags=re.IGNORECASE).lower()
            if not re.fullmatch(r"10\.\d{4,9}/[^\s|\"]+", doi):
                raise ValueError(f"not a DOI or an existing file: {text!r}")
            if doi not in dois:
                dois.append(doi)
    if len(dois) > MAX_LIMIT:
        raise ValueError(f"{len(dois)} DOIs given; the limit is {MAX_LIMIT} per run")
    return dois


def entity_filter(field: str, entities: list[dict]) -> str:
    return f"{field}:" + "|".join(short_id(e).split("/")[-1] for e in entities)


def build_request(args: argparse.Namespace) -> tuple[dict, list[str]]:
    """Return the /works parameters and one note per resolved name."""
    filters, notes, params = [], [], {}
    query = clean_query(args.query or "")
    if query and not args.fulltext:
        field = "title_and_abstract.search.exact" if args.exact else "title_and_abstract.search"
        filters.append(f"{field}:{query}")
    if args.doi:
        # Quoted where needed, because a comma would end the filter value.
        filters.append("doi:" + "|".join(f'"{d}"' if "," in d else d for d in args.doi))
    if args.year:
        filters.append(range_filter("publication_year", args.year))
    if args.citations:
        filters.append(range_filter("cited_by_count", args.citations, bare_is_minimum=True))

    def resolve_all(label: str, kind: str, names: list[str]) -> list[dict]:
        entities = []
        for name in names:
            entity, others = resolve(kind, name)
            entities.append(entity)
            notes.append(f'{label} "{name}" → {describe(entity)}')
            if kind == "authors" and others:
                # One person is often split over several profiles.
                notes.extend(f"near match, not searched: {describe(o)}" for o in others[:4])
        return entities

    if subjects := resolve_all("subject", "subjects", args.subject):
        levels = {short_id(e).split("/")[0] if "/" in short_id(e) else "topics" for e in subjects}
        if len(levels) > 1:
            raise ValueError("give subjects from one level only (topics, subfields, fields or domains)")
        level = levels.pop().removesuffix("s")
        prefix = "topics" if args.subject_match == "any" else "primary_topic"
        filters.append(entity_filter(
            f"{prefix}.id" if level == "topic" else f"{prefix}.{level}.id", subjects))
    if venues := resolve_all("venue", "sources", args.venue):
        # A preprint published later has the journal as its primary location.
        anywhere = any(v.get("type") == "repository" for v in venues)
        filters.append(entity_filter(
            "locations.source.id" if anywhere else "primary_location.source.id", venues))
    if authors := resolve_all("author", "authors", args.author):
        filters.append(entity_filter("authorships.author.id", authors))
    if institutions := resolve_all("institution", "institutions", args.institution):
        filters.append(entity_filter("authorships.institutions.lineage", institutions))
    if args.type:
        filters.append("type:" + "|".join(args.type))
    if args.sdg:
        filters.append("sustainable_development_goals.id:" + "|".join(map(str, args.sdg)))
    if args.oa:
        filters.append("is_oa:true")
    if not query and not filters:
        raise ValueError("give a query or at least one filter")

    sort = args.sort or ("relevance" if query else "cited")
    if sort == "relevance" and not query:
        raise ValueError("--sort relevance needs a query")
    if sort == "newest":
        # Publishers register issues ahead of time; without this, future dates lead the list.
        filters.append(f"to_publication_date:{date.today().isoformat()}")

    if query and args.fulltext:
        params["search"] = query
    if filters:
        params["filter"] = ",".join(filters)
    params["sort"] = SORTS[sort]
    params["per_page"] = max(args.limit, len(args.doi))
    params["select"] = SELECT + (EXPORT_SELECT if args.export else "")
    return params, notes


# --- Work fields -----------------------------------------------------------

def plain(text: str | None) -> str:
    """Strip inline markup and collapse whitespace; titles can carry HTML or MathML."""
    text = re.sub(r"</?[A-Za-z][^<>]*>", "", html.unescape(text or ""))
    return " ".join(text.split())


def author_names(work: dict) -> list[str]:
    names = [(a.get("author") or {}).get("display_name") or a.get("raw_author_name")
             for a in work.get("authorships") or []]
    return [plain(n) for n in names if n]


def venue_name(work: dict) -> str:
    location = work.get("primary_location") or {}
    return plain((location.get("source") or {}).get("display_name") or location.get("raw_source_name"))


def work_url(work: dict) -> str:
    return work.get("doi") or (work.get("primary_location") or {}).get("landing_page_url") or work["id"]


def oa_link(work: dict) -> tuple[str, str] | None:
    """('PDF', url) when a PDF is known, ('OA page', url) for a landing page, else None."""
    pdf = (work.get("best_oa_location") or {}).get("pdf_url")
    if pdf:
        return "PDF", pdf
    url = (work.get("open_access") or {}).get("oa_url")
    return ("OA page", url) if url else None


def abstract_text(work: dict) -> str:
    """Rebuild the abstract from OpenAlex's word -> positions index."""
    index = work.get("abstract_inverted_index") or {}
    words = sorted((position, word) for word, positions in index.items() for position in positions)
    return plain(" ".join(word for _, word in words))


def fallback_abstract(doi: str) -> tuple[str, str, list[str]]:
    """(text, source, sources that failed) from Crossref, then Semantic Scholar."""
    quoted, failed = urllib.parse.quote(doi, safe="/"), []
    for source, url in (("Crossref", CROSSREF + quoted),
                        ("Semantic Scholar", f"{SEMANTIC_SCHOLAR}{quoted}?fields=abstract")):
        if source == "Semantic Scholar":
            time.sleep(1)  # its keyless limit is about one request a second
        try:
            data = get_json(url)
        except ApiError as exc:
            if exc.status != 404:
                failed.append(source)
            continue
        raw = (data.get("message") or data).get("abstract") or ""
        # Crossref sends JATS XML; closing tags separate paragraphs.
        text = re.sub(r"^Abstract[\s:.]+", "", plain(re.sub(r"</jats:[a-z]+>", " ", raw)))
        if len(text) >= MIN_ABSTRACT:
            return text, source, failed
    return "", "", failed


def add_abstracts(works: list[dict]) -> None:
    """Set each work's `abstract` and, where it needs explaining, `abstract_note`."""
    for work in works:
        text, note = abstract_text(work), ""
        doi = (work.get("doi") or "").removeprefix("https://doi.org/")
        if doi and doi in text.lower():
            text = ""  # some records hold the paper's own citation instead
        if len(text) < MIN_ABSTRACT and doi:
            found, source, failed = fallback_abstract(doi)
            if found:
                text, note = found, f"Abstract from {source}; OpenAlex has no full one."
            else:
                note = "No full abstract in OpenAlex, Crossref or Semantic Scholar."
            if failed:
                note += f" Lookup failed at {' and '.join(failed)}."
        elif not text:
            note = "No abstract in OpenAlex, and no DOI to look up elsewhere."
        work["abstract"], work["abstract_note"] = text, note


# --- Markdown --------------------------------------------------------------

def cell(text: str) -> str:
    return re.sub(r"([\\|\[\]*_`])", r"\\\1", text)


def link(label: str, url: str) -> str:
    for char, code in (("(", "%28"), (")", "%29"), (" ", "%20"), ("|", "%7C")):
        url = url.replace(char, code)
    return f"[{label}]({url})"


def render_header(params: dict, notes: list[str], url: str) -> str:
    lines = []
    if "search" in params:
        lines.append(f"**Full-text search:** `{params['search']}`")
    lines.append("**OpenAlex filters:**" + ("" if "filter" in params else " none"))
    # Split before each `field:` so that text inside a filter value stays whole.
    lines += [f"- `{part}`" for part in re.split(r",(?=[a-z_.]+:)", params.get("filter", "")) if part]
    lines.append(f"\n**Sort:** `{params['sort']}`")
    if notes:
        lines += ["\n**Resolved names:**"] + [f"- {note}" for note in notes]
    lines.append(f"\n**Request:** <{url}>")
    return "\n".join(lines)


def render_table(works: list[dict]) -> str:
    rows = ["| Title | First author & year | Journal / venue | Citations | OA PDF |",
            "|---|---|---|---:|---|"]
    for work in works:
        names = author_names(work)
        first = (names[0] + (" et al." if len(names) > 1 else "")) if names else "Unknown"
        title = link(cell(plain(work.get("display_name")) or "(untitled)"), work_url(work))
        if work.get("is_retracted"):
            title = f"**RETRACTED** {title}"
        oa = oa_link(work)
        rows.append(f"| {title} | {cell(first)}, {work.get('publication_year') or 'n.d.'} "
                    f"| {cell(venue_name(work)) or '–'} | {work.get('cited_by_count') or 0:,} "
                    f"| {link(*oa) if oa else '–'} |")
    return "\n".join(rows)


def render_abstracts(works: list[dict]) -> str:
    parts = ["## Abstracts"]
    for work in works:
        parts.append(f"**{cell(plain(work.get('display_name')) or '(untitled)')}** "
                     f"({work.get('publication_year') or 'n.d.'})")
        parts += [p for p in (cell(work["abstract"]),
                              f"*{work['abstract_note']}*" if work["abstract_note"] else "") if p]
    return "\n\n".join(parts)


# --- Export ----------------------------------------------------------------

# OpenAlex type -> (BibTeX entry, BibTeX venue field, RIS type)
EXPORT_TYPES = {
    "article": ("article", "journal", "JOUR"),
    "review": ("article", "journal", "JOUR"),
    "letter": ("article", "journal", "JOUR"),
    "editorial": ("article", "journal", "JOUR"),
    "data-paper": ("article", "journal", "JOUR"),
    "book": ("book", "", "BOOK"),
    "book-chapter": ("incollection", "booktitle", "CHAP"),
    "conference-paper": ("inproceedings", "booktitle", "CPAPER"),
    "dissertation": ("phdthesis", "school", "THES"),
    "report": ("techreport", "institution", "RPRT"),
    "dataset": ("misc", "howpublished", "DATA"),
    "preprint": ("misc", "howpublished", "UNPB"),
}
EXPORT_FALLBACK = ("misc", "howpublished", "GEN")
LATEX = str.maketrans({"\\": r"\textbackslash{}", "{": r"\{", "}": r"\}", "&": r"\&", "%": r"\%",
                       "$": r"\$", "#": r"\#", "_": r"\_", "~": r"\textasciitilde{}",
                       "^": r"\textasciicircum{}"})


def split_name(name: str) -> tuple[str, str]:
    """(family, given), keeping lowercase particles such as 'van der' with the family name."""
    if "," in name:
        family, given = name.split(",", 1)
        return family.strip(), given.strip()
    words = name.split()
    start = len(words) - 1
    while start > 1 and words[start - 1].islower():
        start -= 1
    return " ".join(words[start:]), " ".join(words[:start])


def cite_key(work: dict, used: set[str]) -> str:
    def ascii_word(text: str) -> str:
        text = unicodedata.normalize("NFKD", text)
        return re.sub(r"[^a-z0-9]", "", text.encode("ascii", "ignore").decode().lower())

    names = author_names(work)
    family = ascii_word(split_name(names[0])[0]) if names else ""
    words = (ascii_word(w) for w in plain(work.get("display_name")).split())
    word = next((w for w in words if len(w) > 3), "")
    base = f"{family or 'anon'}{work.get('publication_year') or ''}{word}"
    key, suffix = base, 1
    while key in used:
        suffix += 1
        key = f"{base}-{suffix}"
    used.add(key)
    return key


def to_bibtex(works: list[dict]) -> str:
    entries, used = [], set()
    for work in works:
        entry, venue_field, _ = EXPORT_TYPES.get(work.get("type"), EXPORT_FALLBACK)
        biblio = work.get("biblio") or {}
        first, last = biblio.get("first_page"), biblio.get("last_page")
        authors = [", ".join(p for p in split_name(n) if p).translate(LATEX)
                   for n in author_names(work)]
        fields = {
            "title": plain(work.get("display_name")).translate(LATEX),
            "author": " and ".join(authors),
            "year": str(work.get("publication_year") or ""),
            venue_field: venue_name(work).translate(LATEX),
            "volume": biblio.get("volume"),
            "number": biblio.get("issue"),
            "pages": f"{first}--{last}" if first and last and first != last else first,
            "doi": (work.get("doi") or "").removeprefix("https://doi.org/"),
            "url": work_url(work),
        }
        body = "".join(f"  {name} = {{{value}}},\n" for name, value in fields.items() if name and value)
        entries.append(f"@{entry}{{{cite_key(work, used)},\n{body}}}\n")
    return "\n".join(entries)


def to_ris(works: list[dict], with_abstracts: bool) -> str:
    records = []
    for work in works:
        biblio = work.get("biblio") or {}
        oa = oa_link(work)
        tags = [("TY", EXPORT_TYPES.get(work.get("type"), EXPORT_FALLBACK)[2]),
                ("TI", plain(work.get("display_name")))]
        tags += [("AU", ", ".join(p for p in split_name(n) if p)) for n in author_names(work)]
        tags += [("PY", work.get("publication_year")), ("T2", venue_name(work)),
                 ("VL", biblio.get("volume")), ("IS", biblio.get("issue")),
                 ("SP", biblio.get("first_page")), ("EP", biblio.get("last_page")),
                 ("DO", (work.get("doi") or "").removeprefix("https://doi.org/")),
                 ("UR", work_url(work)), ("L1", oa[1] if oa and oa[0] == "PDF" else "")]
        if with_abstracts:
            tags.append(("AB", work["abstract"]))
        records.append("".join(f"{tag}  - {value}\n" for tag, value in tags if value) + "ER  - \n")
    return "\n".join(records)


# --- Command line ----------------------------------------------------------

def parse_args(argv: list[str] | None) -> argparse.Namespace:
    def limit(text: str) -> int:
        number = int(text)
        if not 1 <= number <= MAX_LIMIT:
            raise argparse.ArgumentTypeError(f"must be 1 to {MAX_LIMIT}")
        return number

    parser = argparse.ArgumentParser(
        description="Search academic works through OpenAlex and print a Markdown table.",
        epilog="Repeat --subject, --venue, --author, --institution, --type or --sdg to accept any of "
               "the values. Different options combine with AND. Quote values that contain > or <.")
    parser.add_argument("query", nargs="?",
                        help='words (all required), "exact phrases", AND, OR, NOT and parentheses')
    matching = parser.add_mutually_exclusive_group()
    matching.add_argument("--exact", action="store_true",
                          help="match words as written, without stemming")
    matching.add_argument("--fulltext", action="store_true",
                          help="match full text too, not only title and abstract (much broader)")
    parser.add_argument("--doi", action="append", default=[], metavar="DOI|FILE",
                        help="look up known papers: a DOI, or a text file with one DOI per line")
    names = parser.add_argument_group("names, resolved to OpenAlex IDs")
    names.add_argument("--subject", action="append", default=[], metavar="NAME|ID",
                       help="topic, subfield, field or domain, e.g. T10969, subfields/2312, fields/23")
    names.add_argument("--subject-match", choices=("primary", "any"), default="primary",
                       help="match a work's main topic (default) or any of its topics")
    names.add_argument("--venue", action="append", default=[], metavar="NAME|ID|ISSN",
                       help="journal, conference or repository")
    names.add_argument("--author", action="append", default=[], metavar="NAME|ID|ORCID")
    names.add_argument("--institution", action="append", default=[], metavar="NAME|ID|ROR",
                       help="includes its child institutions")
    limits = parser.add_argument_group("filters")
    limits.add_argument("--year", metavar="SPEC", help='2024, 2020-2026, 2020-, ">2021", "<=2000"')
    limits.add_argument("--citations", metavar="SPEC", help='minimum (50), range (50-200) or ">50"')
    limits.add_argument("--type", action="append", default=[], metavar="TYPE",
                        help="article, review, preprint, dataset, book-chapter, ...")
    limits.add_argument("--sdg", action="append", default=[], type=int, choices=range(1, 18),
                        metavar="1-17", help="UN Sustainable Development Goal number")
    limits.add_argument("--oa", action="store_true", help="open-access works only")
    output = parser.add_argument_group("output")
    output.add_argument("--sort", choices=tuple(SORTS),
                        help="default: relevance with a query, otherwise cited")
    output.add_argument("--limit", type=limit, default=10, help=f"1 to {MAX_LIMIT} (default: 10)")
    output.add_argument("--abstracts", action="store_true", help="print abstracts below the table; gaps are filled from Crossref "
                             "and Semantic Scholar")
    output.add_argument("--export", choices=("bibtex", "ris"))
    output.add_argument("--output", type=Path, metavar="FILE",
                        help="write the export to a new file instead of printing it")
    output.add_argument("--dry-run", action="store_true",
                        help="resolve names and print the request without searching works")
    args = parser.parse_args(argv)
    if args.output and not args.export:
        parser.error("--output needs --export")
    if args.output and args.output.exists():
        parser.error(f"{args.output} already exists")
    try:
        args.doi = read_dois(args.doi)
    except (ValueError, OSError) as exc:
        parser.error(str(exc))
    return args


def run(args: argparse.Namespace) -> None:
    params, notes = build_request(args)
    url = build_url("/works", params)
    print(render_header(params, notes, url))
    if args.dry_run:
        return
    data = get_json(url)
    works = data["results"]
    print(f"\n**Matches:** {data['meta']['count']:,}; showing {len(works)}\n")
    if args.doi:
        found = {(w.get("doi") or "").removeprefix("https://doi.org/").lower() for w in works}
        if missing := [d for d in args.doi if d not in found]:
            print("**DOIs without a result:** " + ", ".join(f"`{d}`" for d in missing) + "\n")
    if not works:
        print("No works matched these filters.")
        return
    print(render_table(works))
    if args.abstracts:
        add_abstracts(works)
        print("\n" + render_abstracts(works))
    if args.export:
        text = to_bibtex(works) if args.export == "bibtex" else to_ris(works, args.abstracts)
        if args.output:
            args.output.write_text(text, encoding="utf-8")
            print(f"\nWrote {len(works)} {args.export} records to {args.output.resolve().as_posix()}")
        else:
            print(f"\n```{args.export}\n{text}```")


def main(argv: list[str] | None = None) -> int:
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")
    args = parse_args(argv)
    try:
        run(args)
    except ValueError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 2
    except Unresolved as exc:
        print(exc, file=sys.stderr)
        return 3
    except (ApiError, OSError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
