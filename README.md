# Stablecoin market data

Open data on US-dollar stablecoins: total supply, the 20 largest coins and supply by blockchain.
Compiled by [ChainHandbook](https://chainhandbook.com/data/stablecoins/) from the public [DefiLlama stablecoins API](https://defillama.com/stablecoins).

**Data as of:** 2026-12-10 · refreshed automatically on the 1st of every month.

> For charts, key findings and the daily-refreshed figures, see the live report:
> **https://chainhandbook.com/data/stablecoins/**

## Key figures (2026-12-10)

- Total US-dollar stablecoin supply: **$280.7 billion**
- Tether (USDT): $172.2 billion (61.3% of the market)
- USD Coin (USDC): $69.6 billion (24.8% of the market)
- Largest blockchain by stablecoin supply: Ethereum ($128.4 billion)

## Files

| File | What it contains |
|---|---|
| `data/top_stablecoins.csv` | The 20 largest US-dollar stablecoins: supply, market share, supply 7 and 30 days earlier, price, backing type, number of chains |
| `data/supply_by_chain.csv` | Stablecoin supply on each blockchain above $50 million |
| `data/total_supply_monthly.csv` | Month-end total supply since 2023-12-31 |
| `data/total_supply_daily.csv` | Daily total supply for the most recent 400 days |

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

> ChainHandbook, "Stablecoin Market Report", data as of 2026-12-10, https://chainhandbook.com/data/stablecoins/ (source data: DefiLlama)

## Contact

Questions or custom data requests: hello@chainhandbook.com
