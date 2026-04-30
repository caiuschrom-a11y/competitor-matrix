"""Render a list of competitor profiles into a comparison table."""

from __future__ import annotations

from pathlib import Path

from .extract import CompetitorProfile


def render_html(profiles: list[CompetitorProfile], out: Path) -> Path:
    out.parent.mkdir(parents=True, exist_ok=True)
    headers = "".join(f"<th>{p.name}</th>" for p in profiles)
    # Pricing row
    pricing_cells = "".join(
        f"<td><ul>{''.join('<li>' + (t.get('name') or '') + ': ' + (t.get('price') or '') + '</li>' for t in p.pricing_tiers)}</ul></td>"
        for p in profiles
    )
    # Headline features row
    feat_cells = "".join(
        f"<td><ul>{''.join('<li>' + f + '</li>' for f in p.headline_features)}</ul></td>"
        for p in profiles
    )
    # Integrations row
    intg_cells = "".join(f"<td>{', '.join(p.integrations)}</td>" for p in profiles)
    # Audience row
    aud_cells = "".join(f"<td>{p.target_audience or '—'}</td>" for p in profiles)

    html = f"""<!DOCTYPE html>
<html><head><meta charset="utf-8"><title>Competitor Comparison</title>
<style>
body{{font-family:system-ui,-apple-system,sans-serif;max-width:1200px;margin:0 auto;padding:24px}}
table{{border-collapse:collapse;width:100%;margin-top:18px}}
th,td{{border:1px solid #e5e5e5;padding:10px;vertical-align:top}}
th{{background:#f7f7f7;text-align:left}}
ul{{margin:0;padding-left:18px;font-size:14px}}
</style></head><body>
<h1>Competitor Comparison</h1>
<table>
  <thead><tr><th>Dimension</th>{headers}</tr></thead>
  <tbody>
    <tr><th>Target audience</th>{aud_cells}</tr>
    <tr><th>Pricing tiers</th>{pricing_cells}</tr>
    <tr><th>Headline features</th>{feat_cells}</tr>
    <tr><th>Integrations</th>{intg_cells}</tr>
  </tbody>
</table>
</body></html>
"""
    out.write_text(html, encoding="utf-8")
    return out
