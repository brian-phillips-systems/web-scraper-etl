from __future__ import annotations

import time
from dataclasses import asdict, dataclass
from typing import Iterable
from urllib.parse import urljoin

import requests
from bs4 import BeautifulSoup


@dataclass(frozen=True)
class RawBookRow:
    page: int
    title: str
    price_text: str
    rating_text: str
    availability_text: str
    product_url: str


_RATING_MAP = {
    "Zero": "0",
    "One": "1",
    "Two": "2",
    "Three": "3",
    "Four": "4",
    "Five": "5",
}


def _parse_listing_page(html: str, page: int, base_url: str) -> list[RawBookRow]:
    soup = BeautifulSoup(html, "html.parser")
    rows: list[RawBookRow] = []

    for art in soup.select("article.product_pod"):
        a = art.select_one("h3 a")
        title = (a.get("title") or "").strip() if a else ""
        href = a.get("href") if a else ""
        # href is relative to /catalogue/ on this site
        product_url = urljoin(urljoin(base_url, "catalogue/"), href) if href else ""

        price = ""
        price_el = art.select_one(".price_color")
        if price_el:
            price = price_el.get_text(strip=True)

        rating_word = ""
        rating_el = art.select_one("p.star-rating")
        if rating_el:
            classes = rating_el.get("class") or []
            for c in classes:
                if c != "star-rating":
                    rating_word = c
                    break
        rating_text = _RATING_MAP.get(rating_word, rating_word)

        avail = ""
        avail_el = art.select_one(".availability")
        if avail_el:
            avail = avail_el.get_text(" ", strip=True)

        rows.append(
            RawBookRow(
                page=page,
                title=title,
                price_text=price,
                rating_text=rating_text,
                availability_text=avail,
                product_url=product_url,
            )
        )

    return rows


def iter_raw_rows(
    *,
    base_url: str,
    page_path_template: str,
    pages: Iterable[int],
    user_agent: str,
    timeout_seconds: float,
    sleep_seconds: float,
) -> Iterable[RawBookRow]:
    sess = requests.Session()
    sess.headers.update({"User-Agent": user_agent})

    for p in pages:
        url = urljoin(base_url, page_path_template.format(page=p))
        r = sess.get(url, timeout=timeout_seconds)
        r.raise_for_status()

        for row in _parse_listing_page(r.text, page=p, base_url=base_url):
            yield row

        if sleep_seconds > 0:
            time.sleep(sleep_seconds)


def raw_row_to_dict(row: RawBookRow) -> dict:
    return asdict(row)
