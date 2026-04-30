"""Pull a competitor's pricing/features from their website."""

from __future__ import annotations

import json
from dataclasses import dataclass, field

import httpx
from openai import OpenAI
from selectolax.parser import HTMLParser
from tenacity import retry, stop_after_attempt, wait_exponential

DEFAULT_BASE_URL = "http://localhost:11434/v1"
DEFAULT_MODEL = "qwen3-30b"
USER_AGENT = "competitor-matrix/0.1 (research)"


@dataclass
class CompetitorProfile:
    name: str
    homepage_url: str
    pricing_tiers: list[dict] = field(default_factory=list)   # [{name, price, features}]
    headline_features: list[str] = field(default_factory=list)
    integrations: list[str] = field(default_factory=list)
    target_audience: str | None = None


@retry(stop=stop_after_attempt(2), wait=wait_exponential(min=1, max=4))
def fetch_text(url: str) -> str:
    with httpx.Client(headers={"User-Agent": USER_AGENT}, timeout=20.0, follow_redirects=True) as c:
        try:
            r = c.get(url)
            r.raise_for_status()
        except httpx.HTTPError:
            return ""
    tree = HTMLParser(r.text)
    for tag in ("script", "style", "nav", "footer"):
        for n in tree.css(tag):
            n.decompose()
    body = tree.css_first("body")
    return body.text(separator=" ", strip=True)[:8000] if body else ""


PROMPT = """You extract a B2B SaaS competitor's profile from website text.

Output STRICT JSON:
{
  "pricing_tiers": [{"name": str, "price": str, "features": [str]}],
  "headline_features": ["3-7 differentiator features"],
  "integrations": ["e.g. Slack, Salesforce, Zapier"],
  "target_audience": "string or null"
}

Rules:
- Use null/[] when unknown — DON'T guess.
- "price": include billing cadence ("$99/mo per user", "$1,500/yr flat", etc).
- features: as worded by the company, not paraphrased.
"""


@retry(stop=stop_after_attempt(2), wait=wait_exponential(min=1, max=4))
def extract_profile(*, name: str, homepage_url: str, pricing_url: str | None = None,
                     client: OpenAI | None = None) -> CompetitorProfile:
    text = fetch_text(homepage_url)
    if pricing_url:
        text += "\n\n" + fetch_text(pricing_url)

    c = client or OpenAI(base_url=DEFAULT_BASE_URL, api_key="lm-studio")
    resp = c.chat.completions.create(
        model=DEFAULT_MODEL,
        messages=[{"role": "system", "content": PROMPT}, {"role": "user", "content": f"Competitor: {name}\n\nWebsite text:\n{text[:7000]}"}],
        max_tokens=2000, temperature=0.0,
        response_format={"type": "json_object"},
    )
    raw = (resp.choices[0].message.content or "").strip()
    if raw.startswith("```"):
        raw = raw.strip("`").lstrip("json").strip()
    data = json.loads(raw)
    return CompetitorProfile(
        name=name, homepage_url=homepage_url,
        pricing_tiers=list(data.get("pricing_tiers", []) or []),
        headline_features=list(data.get("headline_features", []) or []),
        integrations=list(data.get("integrations", []) or []),
        target_audience=data.get("target_audience"),
    )
