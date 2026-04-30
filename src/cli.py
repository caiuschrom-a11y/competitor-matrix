"""competitor-matrix CLI."""

from __future__ import annotations

import csv
import json
from pathlib import Path

import click

from .extract import extract_profile
from .render import render_html


@click.group()
def cli() -> None:
    """B2B SaaS competitor comparison-matrix generator."""


@cli.command()
@click.option("--csv-file", type=click.Path(exists=True, path_type=Path), required=True,
               help="CSV: columns name,homepage_url,pricing_url(optional)")
@click.option("--out", type=click.Path(path_type=Path), required=True)
def build(csv_file: Path, out: Path) -> None:
    """Build a comparison matrix HTML from a CSV of competitors."""
    profiles = []
    with csv_file.open(encoding="utf-8") as f:
        for row in csv.DictReader(f):
            try:
                p = extract_profile(
                    name=row["name"], homepage_url=row["homepage_url"],
                    pricing_url=row.get("pricing_url") or None,
                )
            except Exception as e:
                click.echo(f"  ERROR {row['name']}: {e}", err=True)
                continue
            profiles.append(p)
            click.echo(f"  ✓ {p.name}: {len(p.pricing_tiers)} tiers, {len(p.headline_features)} features")

    render_html(profiles, out)
    click.echo(f"wrote {out}")


if __name__ == "__main__":
    cli()
