"""Refresh the stablecoin CSVs and README from the public DefiLlama stablecoins API.
Runs monthly via .github/workflows/update.yml. Uses only the Python standard library.
If the API fails, the existing files are left untouched."""
import csv, json, os, sys, urllib.request
from datetime import datetime, timezone

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, 'data')
PAGE = 'https://chainhandbook.com/data/stablecoins/'


def get(url):
    req = urllib.request.Request(url, headers={'User-Agent': 'stablecoin-data monthly update'})
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.load(r)


try:
    assets = get('https://stablecoins.llama.fi/stablecoins?includePrices=true')['peggedAssets']
    hist = get('https://stablecoins.llama.fi/stablecoincharts/all')
except Exception as e:
    print('fetch failed, keeping existing files:', e)
    sys.exit(0)

usd = lambda d: (d or {}).get('peggedUSD', 0) or 0
coins, chains = [], {}
for a in assets:
    if a.get('pegType') != 'peggedUSD':
        continue
    now = usd(a.get('circulating'))
    if now < 1e8:
        continue
    coins.append({'name': a['name'], 'symbol': a['symbol'], 'mechanism': a.get('pegMechanism', ''),
                  'supply': now, 'prevWeek': usd(a.get('circulatingPrevWeek')),
                  'prevMonth': usd(a.get('circulatingPrevMonth')), 'price': a.get('price'),
                  'chains': len(a.get('chains') or [])})
    for ch, v in (a.get('chainCirculating') or {}).items():
        chains[ch] = chains.get(ch, 0) + usd(v.get('current'))
coins.sort(key=lambda c: -c['supply'])
coins = coins[:20]

series = []
for p in hist:
    v = usd(p.get('totalCirculatingUSD'))
    if v:
        series.append([datetime.fromtimestamp(int(p['date']), timezone.utc).strftime('%Y-%m-%d'), v])
if not series or not coins:
    print('empty response, keeping existing files')
    sys.exit(0)
monthly = {}
for d, v in series:
    monthly[d[:7]] = [d, v]
monthly = list(monthly.values())[-37:]
daily = series[-400:]
as_of, total = series[-1]
chain_rows = sorted([[k, v] for k, v in chains.items() if v > 5e7], key=lambda x: -x[1])[:12]

os.makedirs(DATA, exist_ok=True)
blank = lambda v: round(v) if v else ''


def write(name, header, rows):
    with open(os.path.join(DATA, name), 'w', newline='', encoding='utf-8') as f:
        w = csv.writer(f)
        w.writerow(header)
        w.writerows(rows)


write('top_stablecoins.csv',
      ['rank', 'name', 'symbol', 'backing', 'supply_usd', 'share_pct', 'supply_7_days_ago_usd',
       'supply_30_days_ago_usd', 'price_usd', 'chains'],
      [[i, c['name'], c['symbol'], c['mechanism'], round(c['supply']), f"{c['supply'] / total * 100:.2f}",
        blank(c['prevWeek']), blank(c['prevMonth']), f"{c['price']:.4f}" if c['price'] is not None else '', c['chains']]
       for i, c in enumerate(coins, 1)])
write('supply_by_chain.csv', ['blockchain', 'stablecoin_supply_usd', 'share_pct'],
      [[n, round(v), f'{v / total * 100:.2f}'] for n, v in chain_rows])
write('total_supply_monthly.csv', ['date', 'total_usd_stablecoin_supply'], [[d, round(v)] for d, v in monthly])
write('total_supply_daily.csv', ['date', 'total_usd_stablecoin_supply'], [[d, round(v)] for d, v in daily])

bn = lambda v: f'${v / 1e9:,.1f} billion'
pick = lambda s: next((c for c in coins if c['symbol'] == s), None)
lines = []
for s in ('USDT', 'USDC'):
    c = pick(s)
    if c:
        lines.append(f"- {c['name']} ({s}): {bn(c['supply'])} ({c['supply'] / total * 100:.1f}% of the market)")
readme = f"""# Stablecoin market data

Open data on US-dollar stablecoins: total supply, the 20 largest coins and supply by blockchain.
Compiled by [ChainHandbook]({PAGE}) from the public [DefiLlama stablecoins API](https://defillama.com/stablecoins).

**Data as of:** {as_of} · refreshed automatically on the 1st of every month.

> For charts, key findings and the daily-refreshed figures, see the live report:
> **{PAGE}**

## Key figures ({as_of})

- Total US-dollar stablecoin supply: **{bn(total)}**
{chr(10).join(lines)}
- Largest blockchain by stablecoin supply: {chain_rows[0][0]} ({bn(chain_rows[0][1])})

## Files

| File | What it contains |
|---|---|
| `data/top_stablecoins.csv` | The 20 largest US-dollar stablecoins: supply, market share, supply 7 and 30 days earlier, price, backing type, number of chains |
| `data/supply_by_chain.csv` | Stablecoin supply on each blockchain above $50 million |
| `data/total_supply_monthly.csv` | Month-end total supply since {monthly[0][0]} |
| `data/total_supply_daily.csv` | Daily total supply for the most recent {len(daily)} days |

All amounts are in US dollars, rounded to whole dollars. `share_pct` is a percentage of total supply.
An empty cell means DefiLlama had no value for that field.

## Methodology

- Source: DefiLlama `stablecoins.llama.fi` endpoints, which count tokens in circulation on each blockchain.
- Only US-dollar pegged stablecoins with more than $100 million in circulation are included.
- Supply is the number of tokens in circulation. While a coin holds its peg this is close to its dollar value.
- `backing` is DefiLlama's peg mechanism: `fiat-backed`, `crypto-backed` or `algorithmic`.
- Totals by blockchain can include bridged tokens, so a token may appear on several chains.
- The update script is in `scripts/update.py` and runs through GitHub Actions (`.github/workflows/update.yml`).

## License and citation

Data is shared under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). You may use it for any purpose with attribution.
Underlying figures come from DefiLlama; please credit both.

Suggested citation:

> ChainHandbook, "Stablecoin Market Report", data as of {as_of}, {PAGE} (source data: DefiLlama)

## Contact

Questions or custom data requests: hello@chainhandbook.com
"""
open(os.path.join(ROOT, 'README.md'), 'w', encoding='utf-8').write(readme)
print('updated', as_of, bn(total), len(coins), 'coins')
