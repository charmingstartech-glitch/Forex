# Forex Signal Bot (Telegram) - runs on GitHub Actions

Scans 7 major forex pairs every 5 minutes (Mon-Fri, 06:00-20:59 UTC) using real
market data (yfinance), and posts BUY/SELL alerts to a Telegram channel.
It never places trades. You enter trades manually.

## How a signal is decided
- MACD + trend agree AND at least one strength confirmation
  (RSI extreme, Bollinger Band touch, or volume spike)
- Skipped when market data is stale or volatility is dead (adaptive per pair)
- 4H trend shown as context. 15 min cooldown per pair. 1-5 min suggested duration.

## Real accuracy tracking
Every signal is logged, then scored like the trade you place:
entry price at the entry time shown, exit price after the suggested duration.
Open the `data` branch on GitHub and read `stats.txt` for the real win rate.

## Honest limits
- No bot wins 70-100%. A sustained 55-60% is a strong result.
- Binary payouts (win ~80%, lose 100%) need ~55-58% just to break even.
- Real forex only, no OTC or weekend signals.
- Use DEMO until stats.txt shows 30+ resolved trades above ~58%.
- Flat stakes only. Never Martingale.
- GitHub scheduled runs can start a few minutes late. Yahoo can rate-limit cloud IPs.

## Setup
1. Repo must be PUBLIC (free unlimited Actions minutes). Secrets stay private.
2. Settings > Secrets and variables > Actions > add secrets:
   TELEGRAM_BOT_TOKEN and TELEGRAM_CHAT_ID (e.g. @yourchannel)
3. Actions tab > Forex Signal Bot > Run workflow (test run).
