# competitor-matrix

Auto-generate B2B SaaS competitor comparison matrices. Pulls each
competitor's pricing + features from their website, Qwen normalizes,
emits a side-by-side HTML/CSV table.

## Use cases

- Marketing teams maintaining "X vs Y" pages (massive SEO traffic
  potential)
- Product teams running competitive intel
- VC analysts evaluating crowded markets

## Pricing

- $99 per snapshot (5-10 competitors)
- $499/mo subscription (refresh weekly, monitor for changes)
- $1,999/mo agency tier (multi-product, white-label)

## Run

```powershell
cd C:\openclaw-products\competitor-matrix
python -m venv .venv
.\.venv\Scripts\activate
pip install -e .

# CSV: name,homepage_url,pricing_url
matrix build --csv-file competitors.csv --out matrix.html
```

## Roadmap
- [ ] Schedule weekly refresh; diff vs last week
- [ ] Slack / email alerts on price changes
- [ ] SVG export for blog-post embedding
- [ ] G2/Capterra rating integration
