import os
import re
import html
import time
import httpx

OPENALEX_URL = "https://api.openalex.org/works"
CROSSREF_URL = "https://api.crossref.org/works"

HEADERS = {
    "User-Agent": "SYNAPSE-Research-Library/3.0",
    "Accept": "application/json",
}


def reconstruct_abstract(index):
    if not isinstance(index, dict):
        return ""

    positions = []

    for word, locations in index.items():
        if not isinstance(word, str):
            continue

        if not isinstance(locations, list):
            continue

        for position in locations:
            if isinstance(position, int) and position >= 0:
                positions.append((position, word))

    positions.sort(key=lambda item: item[0])

    return " ".join(
        word for _, word in positions
    )[:3000]


def clean_text(value):
    if not isinstance(value, str):
        return ""

    value = re.sub(r"<[^>]+>", " ", value)
    value = html.unescape(value)

    return " ".join(value.split())


def normalize_doi(value):
    value = str(value or "").strip()

    for prefix in (
        "https://doi.org/",
        "http://doi.org/",
        "https://dx.doi.org/",
    ):
        if value.lower().startswith(prefix):
            value = value[len(prefix):]
            break

    return value.lower()


def fetch_json(url, params):
    try:
        with httpx.Client(
            timeout=15.0,
            follow_redirects=True,
        ) as client:

            response = client.get(
                url,
                params=params,
                headers=HEADERS,
            )

            response.raise_for_status()

            data = response.json()

            if not isinstance(data, dict):
                return None, "invalid_response"

            return data, None

    except httpx.HTTPStatusError as exc:
        return None, f"http_{exc.response.status_code}"

    except httpx.TimeoutException:
        return None, "request_timeout"

    except httpx.RequestError:
        return None, "connection_error"

    except ValueError:
        return None, "invalid_json"


def search_openalex(query, limit):
    params = {
        "search": query,
        "per-page": limit,
    }

    key = os.getenv("OPENALEX_API_KEY", "").strip()

    if key:
        params["api_key"] = key

    payload, error = fetch_json(
        OPENALEX_URL,
        params
    )

    if error:
        return [], error

    works = payload.get("results")

    if not isinstance(works, list):
        return [], "invalid_results"

    papers = []

    for work in works:
        if not isinstance(work, dict):
            continue

        title = clean_text(
            work.get("display_name")
            or work.get("title")
        )

        if not title:
            continue

        authors = []

        for entry in work.get("authorships") or []:
            if not isinstance(entry, dict):
                continue

            author = entry.get("author") or {}

            if isinstance(author, dict):
                name = clean_text(
                    author.get("display_name")
                )

                if name:
                    authors.append(name)

        doi = normalize_doi(work.get("doi"))

        doi_url = (
            "https://doi.org/" + doi
            if doi else ""
        )

        abstract = reconstruct_abstract(
            work.get("abstract_inverted_index")
        )

        location = work.get("primary_location") or {}
        journal = location.get("source") or {}

        access = work.get("open_access") or {}

        papers.append({
            "title": title,
            "authors": authors[:12],
            "year": work.get("publication_year"),
            "abstract": abstract,
            "abstract_available": bool(abstract),
            "url": doi_url or work.get("id") or "",
            "doi": doi_url,
            "source": "OpenAlex",
            "publication_id": work.get("id"),
            "publication_type": work.get("type"),
            "journal": journal.get("display_name"),
            "citation_count": work.get("cited_by_count"),
            "open_access": access.get("is_oa"),
            "open_access_url": access.get("oa_url"),
            "evidence_basis": (
                "title_and_abstract_excerpt"
                if abstract else "title_only"
            ),
            "scientifically_verified": False,
        })

    return papers, None


def search_crossref(query, limit):
    params = {
        "query.bibliographic": query,
        "rows": limit,
    }

    payload, error = fetch_json(
        CROSSREF_URL,
        params
    )

    if error:
        return [], error

    message = payload.get("message")

    if not isinstance(message, dict):
        return [], "invalid_results"

    works = message.get("items")

    if not isinstance(works, list):
        return [], "invalid_results"

    papers = []

    for work in works:
        if not isinstance(work, dict):
            continue

        titles = work.get("title") or []

        title = clean_text(
            titles[0] if titles else ""
        )

        if not title:
            continue

        authors = []

        for author in work.get("author") or []:
            if not isinstance(author, dict):
                continue

            name = clean_text(
                str(author.get("given") or "")
                + " "
                + str(author.get("family") or "")
            )

            if name:
                authors.append(name)

        year = None

        for field in (
            "published",
            "published-print",
            "published-online",
            "issued",
        ):
            date = work.get(field) or {}
            parts = date.get("date-parts") or []

            if parts and parts[0]:
                year = parts[0][0]
                break

        doi = normalize_doi(work.get("DOI"))

        doi_url = (
            "https://doi.org/" + doi
            if doi else ""
        )

        abstract = clean_text(
            work.get("abstract")
        )[:3000]

        journals = work.get("container-title") or []

        papers.append({
            "title": title,
            "authors": authors[:12],
            "year": year,
            "abstract": abstract,
            "abstract_available": bool(abstract),
            "url": doi_url or work.get("URL") or "",
            "doi": doi_url,
            "source": "Crossref",
            "publication_id": doi or None,
            "publication_type": work.get("type"),
            "journal": journals[0] if journals else None,
            "citation_count": work.get(
                "is-referenced-by-count"
            ),
            "open_access": None,
            "open_access_url": None,
            "evidence_basis": (
                "title_and_abstract_excerpt"
                if abstract else "title_only"
            ),
            "scientifically_verified": False,
        })

    return papers, None


def deduplicate_papers(papers):
    unique = []
    seen_dois = set()
    seen_titles = set()

    for paper in papers:
        doi = normalize_doi(paper.get("doi"))
        title = paper["title"].casefold().strip()

        if title in seen_titles:
            continue

        if doi and doi in seen_dois:
            continue

        seen_titles.add(title)

        if doi:
            seen_dois.add(doi)

        unique.append(paper)

    return unique


def search_scientific_papers(query, limit=5):
    started = time.monotonic()

    query = str(query or "").strip()

    if not query:
        return {
            "papers": [],
            "status": "invalid_query",
            "note": "No scientific search query was provided.",
            "query": query,
        }

    limit = max(1, min(int(limit), 10))

    reports = []

    papers, error = search_openalex(query, limit)

    reports.append({
        "source": "OpenAlex",
        "status": (
            "unavailable" if error
            else "success" if papers
            else "no_results"
        ),
        "error": error,
        "results": len(papers),
    })

    fallback_used = not bool(papers)

    if fallback_used:
        papers, error = search_crossref(
            query,
            limit
        )

        reports.append({
            "source": "Crossref",
            "status": (
                "unavailable" if error
                else "success" if papers
                else "no_results"
            ),
            "error": error,
            "results": len(papers),
        })

    papers = deduplicate_papers(papers)[:limit]

    for number, paper in enumerate(papers, 1):
        paper["reference_id"] = f"R{number}"

    if papers:
        status = "success"

    elif all(
        report["status"] == "unavailable"
        for report in reports
    ):
        status = "unavailable"

    else:
        status = "no_results"

    return {
        "papers": papers,
        "status": status,
        "query": query,
        "total_results": len(papers),
        "sources_used": sorted({
            paper["source"] for paper in papers
        }),
        "source_reports": reports,
        "fallback_used": fallback_used,
        "abstracts_available": sum(
            bool(paper.get("abstract"))
            for paper in papers
        ),
        "elapsed_seconds": round(
            time.monotonic() - started, 3
        ),
        "scientific_verification": "not_assessed",
        "note": (
            "Publication metadata was retrieved from "
            "external scholarly indexes. Abstracts may "
            "be incomplete. Full texts, peer-review "
            "status and scientific validity have not "
            "been independently verified."
        ),
    }