#!/usr/bin/env python3
"""Scrape company websites into a websiteContent column.

Each unique domain is fetched once (homepage plus key inner pages). Contacts
that share a domain reuse the cached scrape. Output keeps every input row.
"""

from __future__ import annotations

import argparse
import asyncio
import json
import re
import sys
from pathlib import Path
from urllib.parse import urljoin, urlparse

import aiohttp
from bs4 import BeautifulSoup

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from lib.csv_util import company_domain, ensure_columns, read_csv, write_csv  # noqa: E402

try:
    import trafilatura
except ImportError:  # pragma: no cover
    trafilatura = None


USER_AGENT = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36"
)
INNER_HINTS = (
    "about",
    "company",
    "who-we-are",
    "who we are",
    "product",
    "service",
    "solution",
    "capabilit",
    "industr",
    "market",
    "customer",
    "client",
    "case-stud",
    "case stud",
    "project",
    "application",
    "equipment",
)
SKIP_HINTS = (
    "blog",
    "news",
    "career",
    "job",
    "privacy",
    "login",
    "cart",
    "checkout",
    "terms",
    "cookie",
    ".pdf",
    ".jpg",
    ".png",
    ".gif",
    "tag/",
    "feed",
)
SEED_PATHS = ("/about", "/about-us", "/services", "/case-studies", "/industries", "/company")
PARKED_MARKERS = ("domain is for sale", "buy this domain", "parked domain", "this domain may be for sale")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", required=True, help="CSV with company domains")
    parser.add_argument("--output", required=True, help="CSV with websiteContent added")
    parser.add_argument("--cache-dir", default="data/scrape-cache", help="Domain-level cache directory")
    parser.add_argument("--concurrency", type=int, default=12)
    parser.add_argument("--timeout", type=int, default=15)
    parser.add_argument("--max-inner", type=int, default=8)
    parser.add_argument("--max-chars", type=int, default=24000)
    return parser.parse_args()


def cache_path(cache_dir: Path, domain: str) -> Path:
    safe = re.sub(r"[^a-z0-9.-]+", "_", domain.lower())
    return cache_dir / f"{safe}.json"


def visible_text(html: str) -> str:
    soup = BeautifulSoup(html, "lxml")
    for tag in soup(["script", "style", "noscript", "svg", "nav", "header", "footer"]):
        tag.decompose()
    text = soup.get_text("\n", strip=True)
    return re.sub(r"\n{3,}", "\n\n", text)


def extract_page(html: str, url: str) -> tuple[str, str]:
    title = ""
    soup = BeautifulSoup(html, "lxml")
    if soup.title and soup.title.string:
        title = soup.title.string.strip()
    text = ""
    if trafilatura is not None:
        text = trafilatura.extract(html, url=url, favor_recall=True, include_comments=False) or ""
    if len(text) < 200:
        text = visible_text(html)
    return title or url, text[:6000]


def same_host(url: str, domain: str) -> bool:
    host = (urlparse(url).hostname or "").lower().removeprefix("www.")
    return host == domain or host.endswith("." + domain)


def pick_inner_links(html: str, base_url: str, domain: str, limit: int) -> list[str]:
    soup = BeautifulSoup(html, "lxml")
    scored: list[tuple[int, int, str]] = []
    seen: set[str] = set()
    for anchor in soup.find_all("a", href=True):
        href = urljoin(base_url, anchor["href"]).split("#", 1)[0]
        if not href.startswith("http") or not same_host(href, domain):
            continue
        path = urlparse(href).path.lower()
        label = f"{path} {anchor.get_text(' ', strip=True).lower()}"
        if any(skip in label for skip in SKIP_HINTS):
            continue
        hits = sum(1 for hint in INNER_HINTS if hint in label)
        if hits == 0:
            continue
        if href in seen:
            continue
        seen.add(href)
        depth = path.strip("/").count("/")
        scored.append((hits, -depth, href))
    scored.sort(reverse=True)
    return [href for _, _, href in scored[:limit]]


async def fetch(session: aiohttp.ClientSession, url: str, timeout: int) -> tuple[str, str]:
    last_error = ""
    for _ in range(2):
        try:
            async with session.get(url, timeout=aiohttp.ClientTimeout(total=timeout), allow_redirects=True) as resp:
                if resp.status >= 400:
                    last_error = f"http_{resp.status}"
                    continue
                ctype = resp.headers.get("Content-Type", "")
                if "html" not in ctype and "text" not in ctype and ctype:
                    last_error = "not_html"
                    continue
                html = await resp.text(errors="ignore")
                return str(resp.url), html
        except Exception as exc:  # noqa: BLE001
            last_error = str(exc)
    raise RuntimeError(last_error or "fetch_failed")


async def scrape_domain(
    session: aiohttp.ClientSession,
    domain: str,
    timeout: int,
    max_inner: int,
    max_chars: int,
) -> dict[str, str]:
    homepage_html = ""
    final_url = ""
    errors: list[str] = []
    for candidate in (f"https://{domain}", f"https://www.{domain}", f"http://{domain}", f"http://www.{domain}"):
        try:
            final_url, homepage_html = await fetch(session, candidate, timeout)
            break
        except Exception as exc:  # noqa: BLE001
            errors.append(str(exc))
    if not homepage_html:
        return {
            "domain": domain,
            "websiteContent": "",
            "scrape_status": "failed",
            "scrape_error": "; ".join(errors)[:300],
        }

    final_host = (urlparse(final_url).hostname or "").lower().removeprefix("www.")
    if final_host and final_host != domain and not final_host.endswith("." + domain):
        return {
            "domain": domain,
            "websiteContent": "",
            "scrape_status": "redirect",
            "scrape_error": f"redirected_to:{final_host}",
        }

    lowered = homepage_html.lower()
    if any(marker in lowered for marker in PARKED_MARKERS):
        return {
            "domain": domain,
            "websiteContent": "",
            "scrape_status": "parked",
            "scrape_error": "parked_domain",
        }

    pages: list[tuple[str, str, str]] = []
    title, text = extract_page(homepage_html, final_url)
    pages.append((title, final_url, text))

    inner = pick_inner_links(homepage_html, final_url, domain, max_inner)
    for path in SEED_PATHS:
        seed = urljoin(final_url, path)
        if seed not in inner:
            inner.append(seed)
    inner = inner[:max_inner]

    for url in inner:
        try:
            page_url, html = await fetch(session, url, timeout)
        except Exception:
            continue
        page_title, page_text = extract_page(html, page_url)
        if len(page_text) < 80:
            continue
        pages.append((page_title, page_url, page_text))

    blocks = [f"## {title} ({url})\n{text}" for title, url, text in pages if text]
    content = "\n\n".join(blocks)[:max_chars]
    if len(content) >= 300:
        status = "ok"
    elif content:
        status = "thin"
    else:
        status = "failed"
    return {
        "domain": domain,
        "websiteContent": content,
        "scrape_status": status,
        "scrape_error": "",
    }


async def run(args: argparse.Namespace) -> None:
    fieldnames, rows = read_csv(args.input)
    cache_dir = Path(args.cache_dir)
    cache_dir.mkdir(parents=True, exist_ok=True)

    domains = []
    seen = set()
    for row in rows:
        domain = company_domain(row)
        row["companyDomain"] = domain
        if domain and domain not in seen:
            seen.add(domain)
            domains.append(domain)

    results: dict[str, dict[str, str]] = {}
    to_fetch: list[str] = []
    for domain in domains:
        path = cache_path(cache_dir, domain)
        if path.exists():
            results[domain] = json.loads(path.read_text(encoding="utf-8"))
        else:
            to_fetch.append(domain)

    semaphore = asyncio.Semaphore(max(1, args.concurrency))
    headers = {"User-Agent": USER_AGENT, "Accept": "text/html,application/xhtml+xml"}

    async with aiohttp.ClientSession(headers=headers) as session:
        async def worker(domain: str) -> None:
            async with semaphore:
                result = await scrape_domain(session, domain, args.timeout, args.max_inner, args.max_chars)
                results[domain] = result
                cache_path(cache_dir, domain).write_text(json.dumps(result), encoding="utf-8")

        await asyncio.gather(*(worker(domain) for domain in to_fetch))

    for row in rows:
        result = results.get(row.get("companyDomain", ""), {})
        row["websiteContent"] = result.get("websiteContent", "")
        row["scrape_status"] = result.get("scrape_status", "missing_domain")
        row["scrape_error"] = result.get("scrape_error", "")

    out_fields = ensure_columns(fieldnames, ["companyDomain", "websiteContent", "scrape_status", "scrape_error"])
    write_csv(args.output, out_fields, rows)

    statuses: dict[str, int] = {}
    for result in results.values():
        statuses[result.get("scrape_status", "unknown")] = statuses.get(result.get("scrape_status", "unknown"), 0) + 1
    print(f"rows={len(rows)}")
    print(f"unique_domains={len(domains)}")
    print(f"fetched_now={len(to_fetch)}")
    print(f"cache_hits={len(domains) - len(to_fetch)}")
    for key, value in sorted(statuses.items()):
        print(f"status_{key}={value}")
    print(f"wrote={args.output}")


def main() -> None:
    args = parse_args()
    asyncio.run(run(args))


if __name__ == "__main__":
    main()
