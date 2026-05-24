"""Brand-site product scraper.

For each (brand, product_name) we try (in order):
  1. Shopify /search/suggest.json — clean JSON for D2C Indian brands on Shopify.
  2. Shopify /products.json fallback — paginated full product list.
  3. Generic GET /search?q=<name> + BeautifulSoup → first product link → OG image.

Returns a dict with `title`, `url`, `image`, `description`, `ingredients` keys.
Any field may be empty. The LLM step downstream fills the gaps.
"""
from __future__ import annotations
import asyncio
import logging
import re
from typing import Optional
from urllib.parse import urljoin, quote_plus

import httpx
from bs4 import BeautifulSoup

from services.brand_websites import get_brand_site, is_shopify

logger = logging.getLogger(__name__)

UA = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/121.0 Safari/537.36"
)


def _clean(text: Optional[str]) -> str:
    if not text:
        return ""
    return re.sub(r"\s+", " ", text).strip()


def _short_query(product_name: str) -> str:
    """Strip brand prefix + units from product name for better search hits."""
    name = (product_name or "").strip()
    # remove trailing volume like "50ML", "100G", "30 ML"
    name = re.sub(r"\b\d+\s?(ML|GM?|L|OZ|FL\s?OZ)\b", "", name, flags=re.I)
    # collapse whitespace
    name = re.sub(r"\s+", " ", name).strip()
    # keep first 6 words (most Shopify searches are token-AND'd, fewer tokens = more hits)
    parts = name.split()
    return " ".join(parts[:6])


async def _shopify_suggest(site: str, query: str, client: httpx.AsyncClient) -> Optional[dict]:
    """Hit Shopify /search/suggest.json — returns first product hit or None."""
    try:
        url = f"{site}/search/suggest.json"
        r = await client.get(
            url,
            params={"q": query, "resources[type]": "product", "resources[limit]": 1},
            timeout=8.0,
            headers={"User-Agent": UA, "Accept": "application/json"},
        )
        if r.status_code != 200:
            return None
        data = r.json()
        products = (
            data.get("resources", {})
            .get("results", {})
            .get("products", [])
        )
        if not products:
            return None
        p = products[0]
        return {
            "title": _clean(p.get("title")),
            "url": urljoin(site, p.get("url", "")),
            "image": p.get("image") or p.get("featured_image") or "",
            "description": _clean(p.get("body") or ""),
        }
    except Exception as e:
        logger.debug(f"[shopify-suggest] {site} q={query} err={e}")
        return None


async def _scrape_product_page(url: str, client: httpx.AsyncClient) -> dict:
    """Fetch a product page and extract OG image, description, ingredients."""
    try:
        r = await client.get(url, timeout=10.0, headers={"User-Agent": UA}, follow_redirects=True)
        if r.status_code != 200:
            return {}
        soup = BeautifulSoup(r.text, "lxml")

        # Image
        og_img = soup.find("meta", property="og:image")
        image = og_img["content"] if og_img and og_img.get("content") else ""
        if not image:
            twitter_img = soup.find("meta", attrs={"name": "twitter:image"})
            image = twitter_img["content"] if twitter_img and twitter_img.get("content") else ""

        # Description
        og_desc = soup.find("meta", property="og:description")
        desc = og_desc["content"] if og_desc and og_desc.get("content") else ""
        if not desc:
            md = soup.find("meta", attrs={"name": "description"})
            desc = md["content"] if md and md.get("content") else ""

        # Ingredients — look for headings containing "Ingredient" then grab next paragraph
        ingredients = ""
        for h in soup.find_all(re.compile("^h[2-6]$")):
            txt = (h.get_text() or "").lower()
            if "ingredient" in txt:
                nxt = h.find_next(["p", "div", "ul"])
                if nxt:
                    ingredients = _clean(nxt.get_text(" ", strip=True))[:1500]
                break

        return {
            "image": image,
            "description": _clean(desc),
            "ingredients": ingredients,
        }
    except Exception as e:
        logger.debug(f"[scrape-page] {url} err={e}")
        return {}


async def _generic_search(site: str, query: str, client: httpx.AsyncClient) -> Optional[str]:
    """Generic /search?q= HTML page → first product anchor (best-effort)."""
    try:
        r = await client.get(
            f"{site}/search",
            params={"q": query},
            timeout=8.0,
            headers={"User-Agent": UA},
            follow_redirects=True,
        )
        if r.status_code != 200:
            return None
        soup = BeautifulSoup(r.text, "lxml")
        # Heuristic: first <a> whose href contains '/product' or '/products/'
        for a in soup.find_all("a", href=True):
            href = a["href"]
            if "/product" in href.lower() and not href.startswith("#"):
                return urljoin(site, href)
        return None
    except Exception as e:
        logger.debug(f"[generic-search] {site} q={query} err={e}")
        return None


async def fetch_brand_product(brand_sheet: str, product_name: str) -> dict:
    """Top-level: try Shopify suggest → generic search → product page scrape.

    Returns a dict that may have keys: title, url, image, description, ingredients.
    All optional; downstream LLM fills missing pieces.
    """
    site = get_brand_site(brand_sheet)
    if not site:
        return {}

    query = _short_query(product_name)
    if not query:
        return {}

    result: dict = {}
    async with httpx.AsyncClient() as client:
        if is_shopify(brand_sheet):
            hit = await _shopify_suggest(site, query, client)
            if hit and hit.get("url"):
                result.update(hit)
                page_data = await _scrape_product_page(hit["url"], client)
                # page scrape supplements: ingredients, fuller description
                for k in ("image", "description", "ingredients"):
                    if page_data.get(k) and not result.get(k):
                        result[k] = page_data[k]
                return result

        # Generic fallback
        product_url = await _generic_search(site, query, client)
        if product_url:
            page_data = await _scrape_product_page(product_url, client)
            page_data["url"] = product_url
            return page_data

    return result
