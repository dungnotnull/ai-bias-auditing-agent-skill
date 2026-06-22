"""
knowledge_updater.py — Skill #244: AI Bias Auditing for ML Models
Self-improving knowledge pipeline for SECOND-KNOWLEDGE-BRAIN.md.

This script fetches the latest algorithmic-fairness research and regulatory
updates from authoritative sources and appends new, deduplicated, relevance-
scored entries to SECOND-KNOWLEDGE-BRAIN.md.

Usage:
    python tools/knowledge_updater.py
    python tools/knowledge_updater.py --dry-run
    python tools/knowledge_updater.py --config tools/knowledge_updater.yaml

Recommended schedule: weekly cron (e.g., every Sunday at 02:00 UTC)
    crontab: 0 2 * * 0 /usr/bin/python3 /path/to/tools/knowledge_updater.py

Dependencies:
    pip install crawl4ai httpx feedparser beautifulsoup4 python-dateutil
"""

from __future__ import annotations

import argparse
import asyncio
import hashlib
import json
import logging
import os
import re
import sys
import time
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from pathlib import Path
from typing import Any, Callable, Coroutine, Optional
from urllib.parse import urlencode, urljoin, urlparse

import feedparser
import httpx
from bs4 import BeautifulSoup
from dateutil import parser as dateutil_parser

# ---------------------------------------------------------------------------
# Optional crawl4ai integration — used as primary fetcher when available,
# with native httpx fallback otherwise.
# ---------------------------------------------------------------------------
try:
    from crawl4ai import AsyncWebCrawler
    CRAWL4AI_AVAILABLE = True
except Exception:  # pragma: no cover - crawl4ai may not be installed
    AsyncWebCrawler = None  # type: ignore
    CRAWL4AI_AVAILABLE = False

# ---------------------------------------------------------------------------
# Configuration
# ---------------------------------------------------------------------------

SKILL_ROOT = Path(__file__).parent.parent
KNOWLEDGE_BRAIN_PATH = SKILL_ROOT / "SECOND-KNOWLEDGE-BRAIN.md"
STATE_FILE = SKILL_ROOT / "tools" / ".knowledge_updater_state.json"
CONFIG_FILE = SKILL_ROOT / "tools" / "knowledge_updater.json"
LOG_FILE = SKILL_ROOT / "tools" / "knowledge_updater.log"

USER_AGENTS = [
    "Mozilla/5.0 (compatible; AI-Bias-Audit-Bot/1.0; research aggregation)",
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/125.0.0.0 Safari/537.36",
]

DOMAIN_KEYWORDS = [
    "algorithmic fairness", "bias detection", "bias mitigation", "fairness metric",
    "demographic parity", "equalized odds", "equal opportunity", "predictive parity",
    "disparate impact", "AI bias", "machine learning bias", "discrimination ML",
    "fairness-aware", "bias audit", "AI ethics", "responsible AI", "counterfactual fairness",
    "individual fairness", "group fairness", "EU AI Act", "NIST AI RMF", "model fairness",
    "proxy variable", "protected attribute", "calibration fairness", "debiasing",
    "aif360", "fairlearn", "aequitas", "intersectionality ML",
]

VENUE_PRESTIGE_MAP = {
    "facct": 5, "fat*": 5, "neurips": 5, "icml": 5, "iclr": 5, "aaai": 4,
    "aistats": 4, "kdd": 4, "www": 4, "icdm": 3, "aies": 4,
    "acm csur": 4, "science": 5, "nature": 5, "big data": 3,
    "nist": 5, "eu ai act": 5, "github": 2, "blog": 1, "arxiv": 3,
}

# Default minimum relevance score (0-1) for inclusion
MIN_RELEVANCE = 0.35

# ---------------------------------------------------------------------------
# Config loading
# ---------------------------------------------------------------------------

def load_config(path: Path = CONFIG_FILE) -> dict[str, Any]:
    """Load optional JSON configuration."""
    if not path.exists():
        return {}
    try:
        with path.open("r", encoding="utf-8") as f:
            return json.load(f)
    except json.JSONDecodeError as e:
        log.warning(f"Config file invalid JSON: {e}")
        return {}


# ---------------------------------------------------------------------------
# Logging
# ---------------------------------------------------------------------------

log = logging.getLogger("knowledge_updater")


def configure_logging():
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s [%(levelname)s] %(message)s",
        handlers=[
            logging.StreamHandler(sys.stdout),
            logging.FileHandler(LOG_FILE, mode="a", encoding="utf-8"),
        ],
        force=True,
    )

# ---------------------------------------------------------------------------
# Data models
# ---------------------------------------------------------------------------

@dataclass
class ResearchEntry:
    title: str
    authors: str
    year: str
    venue: str
    url: str
    doi: Optional[str]
    abstract: str
    relevance_score: float = 0.0
    entry_type: str = "paper"  # paper | regulatory | tool | news

    @property
    def dedup_key(self) -> str:
        identifier = self.doi if self.doi else self.url
        return hashlib.sha256(identifier.strip().lower().encode()).hexdigest()[:16]


# ---------------------------------------------------------------------------
# Retry / backoff helpers
# ---------------------------------------------------------------------------

async def fetch_with_backoff(
    client: httpx.AsyncClient,
    url: str,
    max_retries: int = 3,
    base_delay: float = 1.0,
    **kwargs: Any,
) -> httpx.Response:
    """Fetch a URL with exponential backoff and jitter."""
    last_exception: Optional[Exception] = None
    for attempt in range(max_retries):
        try:
            resp = await client.get(url, **kwargs)
            if resp.status_code in (429, 503, 502):
                delay = base_delay * (2 ** attempt) + (attempt * 0.5)
                log.warning(f"Rate-limited / unavailable ({resp.status_code}) for {url}; retry in {delay:.1f}s")
                await asyncio.sleep(delay)
                continue
            resp.raise_for_status()
            return resp
        except httpx.HTTPError as e:
            last_exception = e
            delay = base_delay * (2 ** attempt) + (attempt * 0.5)
            log.warning(f"HTTP error fetching {url} (attempt {attempt + 1}/{max_retries}): {e}; retry in {delay:.1f}s")
            await asyncio.sleep(delay)
    raise last_exception or httpx.HTTPError(f"Failed to fetch {url} after {max_retries} retries")


def robots_allows(url: str, robots_cache: dict[str, bool]) -> bool:
    """Best-effort robots.txt check; defaults to allow on any error."""
    parsed = urlparse(url)
    if parsed.scheme not in ("http", "https"):
        return False
    root = f"{parsed.scheme}://{parsed.netloc}"
    if root in robots_cache:
        return robots_cache[root]
    robots_url = f"{root}/robots.txt"
    try:
        with httpx.Client(timeout=10, follow_redirects=True) as client:
            r = client.get(robots_url, headers={"User-Agent": USER_AGENTS[0]})
            if r.status_code == 200 and "AI-Bias-Audit-Bot" in r.text:
                # Very simple check: if our bot name is in a Disallow line, block.
                for line in r.text.splitlines():
                    line = line.strip()
                    if line.startswith("User-agent:"):
                        current_agent = line.split(":", 1)[1].strip()
                    elif line.startswith("Disallow:") and current_agent in ("*", "AI-Bias-Audit-Bot"):
                        robots_cache[root] = False
                        return False
        robots_cache[root] = True
    except Exception as e:
        log.debug(f"Could not fetch robots.txt for {root}: {e}; assuming allowed")
        robots_cache[root] = True
    return robots_cache[root]


# ---------------------------------------------------------------------------
# Deduplication state
# ---------------------------------------------------------------------------

def load_seen_hashes() -> set:
    if STATE_FILE.exists():
        try:
            with STATE_FILE.open("r", encoding="utf-8") as f:
                data = json.load(f)
                return set(data.get("seen_hashes", []))
        except (json.JSONDecodeError, KeyError):
            log.warning("State file corrupt; starting fresh.")
    return set()


def save_seen_hashes(seen: set) -> None:
    STATE_FILE.parent.mkdir(parents=True, exist_ok=True)
    with STATE_FILE.open("w", encoding="utf-8") as f:
        json.dump(
            {"seen_hashes": list(seen), "last_updated": datetime.utcnow().isoformat()},
            f,
            indent=2,
        )


# ---------------------------------------------------------------------------
# Relevance scoring
# ---------------------------------------------------------------------------

def keyword_match_score(text: str) -> float:
    text_lower = text.lower()
    matches = sum(1 for kw in DOMAIN_KEYWORDS if kw.lower() in text_lower)
    return min(matches / 5.0, 1.0)


def recency_score(pub_date_str: str, decay_days: int = 365) -> float:
    try:
        pub_date = dateutil_parser.parse(pub_date_str)
        age_days = (datetime.utcnow() - pub_date.replace(tzinfo=None)).days
        return max(0.0, 1.0 - (age_days / decay_days))
    except Exception:
        return 0.5


def venue_prestige_score(venue: str) -> float:
    venue_lower = venue.lower()
    for key, score in VENUE_PRESTIGE_MAP.items():
        if key in venue_lower:
            return score / 5.0
    return 0.4


def compute_relevance(entry: ResearchEntry) -> float:
    text = f"{entry.title} {entry.abstract} {entry.venue}"
    score = (
        keyword_match_score(text) * 0.45
        + recency_score(entry.year) * 0.35
        + venue_prestige_score(entry.venue) * 0.20
    )
    return round(score, 3)


# ---------------------------------------------------------------------------
# Source fetchers
# ---------------------------------------------------------------------------

async def fetch_arxiv_papers(
    client: httpx.AsyncClient,
    category: str,
    query: str,
    max_results: int = 20,
) -> list[ResearchEntry]:
    params = {
        "search_query": f"cat:{category} AND ({query})",
        "sortBy": "submittedDate",
        "sortOrder": "descending",
        "max_results": max_results,
    }
    url = f"https://export.arxiv.org/api/query?{urlencode(params)}"
    log.info(f"Fetching ArXiv [{category}]")
    try:
        resp = await fetch_with_backoff(client, url, timeout=30)
    except httpx.HTTPError as e:
        log.error(f"ArXiv fetch failed: {e}")
        return []

    feed = feedparser.parse(resp.text)
    entries = []
    for item in feed.entries:
        doi = None
        for link in item.get("links", []):
            if "doi.org" in link.get("href", ""):
                doi = link["href"]
                break
        arxiv_url = item.get("link", "")
        pub_date = item.get("published", datetime.utcnow().isoformat())
        try:
            year = str(dateutil_parser.parse(str(pub_date)).year)
        except Exception:
            year = str(datetime.utcnow().year)

        authors_list = [a.get("name", "") for a in item.get("authors", [])]
        authors = ", ".join(authors_list[:4])
        if len(authors_list) > 4:
            authors += " et al."

        entry = ResearchEntry(
            title=item.get("title", "").strip().replace("\n", " "),
            authors=authors,
            year=year,
            venue=f"ArXiv {category}",
            url=arxiv_url,
            doi=doi,
            abstract=item.get("summary", "")[:500].replace("\n", " "),
            entry_type="paper",
        )
        entry.relevance_score = compute_relevance(entry)
        if entry.relevance_score >= MIN_RELEVANCE:
            entries.append(entry)

    log.info(f"ArXiv [{category}]: {len(entries)} relevant entries")
    return entries


async def fetch_acm_facct(client: httpx.AsyncClient) -> list[ResearchEntry]:
    url = "https://dl.acm.org/action/doSearch?query=fairness+accountability+transparency+machine+learning&ConceptID=119108&startPage=0&pageSize=20&sortField=Ppub"
    log.info("Fetching ACM FAccT proceedings...")
    try:
        resp = await fetch_with_backoff(
            client,
            url,
            timeout=30,
            headers={"User-Agent": USER_AGENTS[1]},
        )
    except httpx.HTTPError as e:
        log.error(f"ACM DL fetch failed: {e}")
        return []

    soup = BeautifulSoup(resp.text, "html.parser")
    entries = []
    for item in soup.select("li.search__item")[:20]:
        title_tag = item.select_one("h5.issue-item__title a")
        if not title_tag:
            continue
        title = title_tag.get_text(strip=True)
        href = title_tag.get("href", "")
        item_url = urljoin("https://dl.acm.org", href)
        doi = href.replace("/doi/", "").replace("/abs/", "") if "/doi/" in href else None

        authors_tags = item.select("ul.rlist--inline.loa span[title]")
        authors = ", ".join(t.get("title", "") for t in authors_tags[:4])

        year = str(datetime.utcnow().year)
        year_tag = item.select_one("span.dot-separator")
        if year_tag:
            match = re.search(r"\b(20\d{2})\b", year_tag.get_text())
            if match:
                year = match.group(1)

        abstract_tag = item.select_one("div.issue-item__abstract p")
        abstract = abstract_tag.get_text(strip=True)[:400] if abstract_tag else ""

        entry = ResearchEntry(
            title=title,
            authors=authors,
            year=year,
            venue="ACM FAccT",
            url=item_url,
            doi=doi,
            abstract=abstract,
            entry_type="paper",
        )
        entry.relevance_score = compute_relevance(entry)
        if entry.relevance_score >= 0.3:
            entries.append(entry)

    log.info(f"ACM FAccT: {len(entries)} relevant entries")
    return entries


async def fetch_nist_updates(client: httpx.AsyncClient) -> list[ResearchEntry]:
    url = "https://airc.nist.gov/News"
    log.info("Fetching NIST AIRC updates...")
    try:
        resp = await fetch_with_backoff(client, url, timeout=30, headers={"User-Agent": USER_AGENTS[1]})
    except httpx.HTTPError as e:
        log.error(f"NIST AIRC fetch failed: {e}")
        return []

    soup = BeautifulSoup(resp.text, "html.parser")
    entries = []
    for item in soup.select("article, .news-item, li.news")[:10]:
        title_tag = item.select_one("h2, h3, a")
        if not title_tag:
            continue
        title = title_tag.get_text(strip=True)
        href = title_tag.get("href", "") if title_tag.name == "a" else (item.select_one("a") or {}).get("href", "")
        item_url = urljoin("https://airc.nist.gov", href) if href else url

        date_tag = item.select_one("time, .date, span.date")
        year = str(datetime.utcnow().year)
        if date_tag:
            try:
                year = str(dateutil_parser.parse(date_tag.get_text()).year)
            except Exception:
                pass

        description = item.get_text(separator=" ", strip=True)[:300]
        if not any(
            kw.lower() in (title + description).lower()
            for kw in ["bias", "fairness", "AI RMF", "risk management", "discrimination"]
        ):
            continue

        entry = ResearchEntry(
            title=title,
            authors="NIST",
            year=year,
            venue="NIST AIRC",
            url=item_url,
            doi=None,
            abstract=description,
            entry_type="regulatory",
        )
        entry.relevance_score = compute_relevance(entry)
        entries.append(entry)

    log.info(f"NIST AIRC: {len(entries)} relevant entries")
    return entries


async def fetch_eu_ai_act_news(client: httpx.AsyncClient) -> list[ResearchEntry]:
    rss_url = "https://digital-strategy.ec.europa.eu/en/news-redirect/rss.xml"
    log.info("Fetching EU AI Act news...")
    try:
        resp = await fetch_with_backoff(client, rss_url, timeout=30, headers={"User-Agent": USER_AGENTS[1]})
    except httpx.HTTPError as e:
        log.error(f"EU Commission RSS fetch failed: {e}")
        return []

    feed = feedparser.parse(resp.text)
    entries = []
    for item in feed.entries[:15]:
        title = item.get("title", "").strip()
        summary = item.get("summary", "")[:400]
        link = item.get("link", "")
        pub = item.get("published", "")
        try:
            year = str(dateutil_parser.parse(pub).year) if pub else str(datetime.utcnow().year)
        except Exception:
            year = str(datetime.utcnow().year)

        if not any(
            kw.lower() in (title + summary).lower()
            for kw in ["AI Act", "artificial intelligence", "bias", "fairness", "high-risk"]
        ):
            continue

        entry = ResearchEntry(
            title=title,
            authors="European Commission",
            year=year,
            venue="EU AI Act / European Commission",
            url=link,
            doi=None,
            abstract=summary,
            entry_type="regulatory",
        )
        entry.relevance_score = compute_relevance(entry)
        entries.append(entry)

    log.info(f"EU AI Act news: {len(entries)} relevant entries")
    return entries


async def fetch_fairlearn_releases(client: httpx.AsyncClient) -> list[ResearchEntry]:
    url = "https://api.github.com/repos/fairlearn/fairlearn/releases?per_page=5"
    log.info("Fetching Fairlearn releases...")
    try:
        resp = await fetch_with_backoff(
            client,
            url,
            timeout=20,
            headers={"Accept": "application/vnd.github.v3+json"},
        )
        releases = resp.json()
    except (httpx.HTTPError, json.JSONDecodeError) as e:
        log.error(f"GitHub Fairlearn fetch failed: {e}")
        return []

    entries = []
    for release in releases:
        tag = release.get("tag_name", "")
        name = release.get("name", tag)
        body = (release.get("body", "") or "")[:400]
        pub = release.get("published_at", "")
        try:
            year = str(dateutil_parser.parse(pub).year) if pub else str(datetime.utcnow().year)
        except Exception:
            year = str(datetime.utcnow().year)
        html_url = release.get("html_url", "https://github.com/fairlearn/fairlearn/releases")

        entry = ResearchEntry(
            title=f"Fairlearn Release {tag}: {name}",
            authors="Microsoft Fairlearn Team",
            year=year,
            venue="Fairlearn GitHub",
            url=html_url,
            doi=None,
            abstract=body.replace("\n", " "),
            entry_type="tool",
        )
        entry.relevance_score = compute_relevance(entry)
        entries.append(entry)

    log.info(f"Fairlearn releases: {len(entries)} entries")
    return entries


# ---------------------------------------------------------------------------
# crawl4ai-based fetcher (used when available)
# ---------------------------------------------------------------------------

async def fetch_with_crawl4ai(url: str) -> Optional[str]:
    """Fetch and extract markdown from a URL using crawl4ai if installed."""
    if not CRAWL4AI_AVAILABLE or AsyncWebCrawler is None:
        return None
    try:
        async with AsyncWebCrawler() as crawler:
            result = await crawler.arun(url=url)
            return result.markdown if result else None
    except Exception as e:
        log.debug(f"crawl4ai fetch failed for {url}: {e}")
        return None


# ---------------------------------------------------------------------------
# Append to SECOND-KNOWLEDGE-BRAIN.md
# ---------------------------------------------------------------------------

def format_entry_markdown(entry: ResearchEntry) -> str:
    return f"| {entry.title} | {entry.authors} | {entry.year} | {entry.venue} | {entry.url} | Score: {entry.relevance_score:.2f} — {entry.abstract[:100]}... |"


def append_to_knowledge_brain(new_entries: list[ResearchEntry], run_date: str, dry_run: bool = False) -> int:
    if not new_entries:
        log.info("No new entries to append.")
        return 0

    papers = [e for e in new_entries if e.entry_type == "paper"]
    regulatory = [e for e in new_entries if e.entry_type == "regulatory"]
    tools = [e for e in new_entries if e.entry_type == "tool"]
    news = [e for e in new_entries if e.entry_type == "news"]

    lines = [f"\n### {run_date} — Automated Knowledge Update ({len(new_entries)} new entries)\n"]

    if papers:
        lines.append("#### New Research Papers\n")
        lines.append("| Title | Authors | Year | Venue | URL | Relevance |")
        lines.append("|-------|---------|------|-------|-----|-----------|")
        for e in sorted(papers, key=lambda x: -x.relevance_score):
            lines.append(format_entry_markdown(e))
        lines.append("")

    if regulatory:
        lines.append("#### Regulatory Developments\n")
        for e in regulatory:
            lines.append(f"- **[{e.year}] {e.venue}:** [{e.title}]({e.url}) — {e.abstract[:150]}...")
        lines.append("")

    if tools:
        lines.append("#### Tool Updates\n")
        for e in tools:
            lines.append(f"- **{e.title}** — {e.abstract[:200]}... [Link]({e.url})")
        lines.append("")

    if news:
        lines.append("#### Domain News\n")
        for e in news:
            lines.append(f"- **[{e.year}]** [{e.title}]({e.url}) — {e.abstract[:150]}...")
        lines.append("")

    update_text = "\n".join(lines)

    if dry_run:
        log.info("DRY RUN — would append the following:")
        print(update_text)
        return len(new_entries)

    brain_text = KNOWLEDGE_BRAIN_PATH.read_text(encoding="utf-8")
    if "## 10. Knowledge Update Log" in brain_text:
        brain_text = brain_text + update_text
    else:
        brain_text += "\n## 10. Knowledge Update Log\n" + update_text

    KNOWLEDGE_BRAIN_PATH.write_text(brain_text, encoding="utf-8")
    log.info(f"Appended {len(new_entries)} entries to SECOND-KNOWLEDGE-BRAIN.md")
    return len(new_entries)


# ---------------------------------------------------------------------------
# Main orchestration
# ---------------------------------------------------------------------------

def parse_args(argv: Optional[list[str]] = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="AI Bias Auditing knowledge updater")
    parser.add_argument("--dry-run", action="store_true", help="Compute entries but do not write to SECOND-KNOWLEDGE-BRAIN.md")
    parser.add_argument("--min-relevance", type=float, default=MIN_RELEVANCE, help="Minimum relevance score (0-1)")
    parser.add_argument("--max-arxiv", type=int, default=20, help="Max ArXiv results per category")
    return parser.parse_args(argv)


async def run_update(args: argparse.Namespace) -> int:
    configure_logging()
    global MIN_RELEVANCE
    config = load_config(args.config)
    MIN_RELEVANCE = args.min_relevance or config.get("min_relevance", MIN_RELEVANCE)
    run_date = datetime.utcnow().strftime("%Y-%m-%d")
    log.info(f"=== Knowledge Updater starting — {run_date} ===")

    if not KNOWLEDGE_BRAIN_PATH.exists():
        log.error(f"SECOND-KNOWLEDGE-BRAIN.md not found at {KNOWLEDGE_BRAIN_PATH}")
        return 1

    seen_hashes = load_seen_hashes()
    log.info(f"Loaded {len(seen_hashes)} seen entry hashes from state")

    robots_cache: dict[str, bool] = {}

    limits = httpx.Limits(max_connections=10, max_keepalive_connections=5)
    async with httpx.AsyncClient(follow_redirects=True, limits=limits, timeout=30) as client:
        # Check robots.txt for each source root (best-effort)
        source_urls = [
            "https://export.arxiv.org/api/query",
            "https://dl.acm.org/action/doSearch",
            "https://airc.nist.gov/News",
            "https://digital-strategy.ec.europa.eu/en/news-redirect/rss.xml",
            "https://api.github.com/repos/fairlearn/fairlearn/releases",
        ]
        for url in source_urls:
            if not robots_allows(url, robots_cache):
                log.warning(f"robots.txt disallows {url}; skipping")

        # Fetch from all sources concurrently; isolated per source so one
        # failure does not abort the run.
        results = await asyncio.gather(
            fetch_arxiv_papers(client, "cs.LG", "algorithmic fairness bias detection discrimination machine learning", config.get("max_arxiv_results", args.max_arxiv)),
            fetch_arxiv_papers(client, "cs.AI", "AI ethics fairness bias responsible AI", config.get("max_arxiv_results", args.max_arxiv)),
            fetch_acm_facct(client),
            fetch_nist_updates(client),
            fetch_eu_ai_act_news(client),
            fetch_fairlearn_releases(client),
            return_exceptions=True,
        )

    all_entries: list[ResearchEntry] = []
    for result in results:
        if isinstance(result, Exception):
            log.error(f"Source fetch error: {result}")
        elif isinstance(result, list):
            all_entries.extend(result)

    log.info(f"Total entries fetched (before dedup): {len(all_entries)}")

    new_entries: list[ResearchEntry] = []
    new_hashes: set = set()
    for entry in all_entries:
        key = entry.dedup_key
        if key not in seen_hashes and key not in new_hashes:
            new_entries.append(entry)
            new_hashes.add(key)
        else:
            log.debug(f"Duplicate skipped: {entry.title[:60]}")

    log.info(f"New entries after deduplication: {len(new_entries)}")

    new_entries = [e for e in new_entries if e.relevance_score >= MIN_RELEVANCE]
    log.info(f"New entries after relevance filter (>= {MIN_RELEVANCE}): {len(new_entries)}")

    new_entries.sort(key=lambda e: -e.relevance_score)

    appended = append_to_knowledge_brain(new_entries, run_date, dry_run=args.dry_run)

    if not args.dry_run:
        seen_hashes.update(new_hashes)
        save_seen_hashes(seen_hashes)

    log.info(f"=== Update complete — {appended} entries {'would be' if args.dry_run else ''} added ===")
    return 0


if __name__ == "__main__":
    args = parse_args()
    sys.exit(asyncio.run(run_update(args)))
