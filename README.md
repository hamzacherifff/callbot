# Call Bot

Watches Discord chat for Solana contract addresses (CAs), looks up the token on
DexScreener, and posts a hype-style embed with the token's image and market cap.

## How it works

1. Someone pastes a Solana contract address in chat (no command needed).
2. The bot detects it with a regex, queries the free DexScreener API.
3. If a matching token/pair is found, it posts an embed with the coin's image
   and market cap in big, bold text.
4. If the string isn't a real token (false positive on the regex), it stays
   silent — no error spam.

## Setup

### 1. Create the Discord bot application
1. Go to https://discord.com/developers/applications -> "New Application"
2. Go to the "Bot" tab -> "Add Bot"
3. Under "Privileged Gateway Intents", turn ON **Message Content Intent**
   (the bot can't read message text without this)
4. Copy the bot token (Bot tab -> "Reset Token" if needed)

### 2. Invite the bot to your server
1. Go to "OAuth2" -> "URL Generator"
2. Check scopes: `bot`
3. Check permissions: `Send Messages`, `Embed Links`, `Read Message History`, `View Channels`
4. Open the generated URL and add the bot to your server

### 3. Install and run locally
```bash
cd callbot
pip install -r requirements.txt
cp .env.example .env
# edit .env and paste in your bot token
python bot.py
```

### 4. Keep it running 24/7 (hosting)
Running it on your own laptop only works while your laptop is on. For 24/7
uptime, deploy it to a small always-on host. Common free/cheap options:
- **Railway** (railway.app) — connect your GitHub repo, set the env var, done
- **Render** (render.com) — similar, has a free tier for background workers
- A cheap VPS (e.g. a $5/mo droplet) if you want full control

Whichever you pick, you just need to set `DISCORD_BOT_TOKEN` (and optionally
`CALL_CHANNEL_IDS`) as environment variables there instead of a local `.env` file.

## Customizing the look (the FOMO factor)

Everything about the embed lives in the `build_call_embed()` function in `bot.py`.
Things you'll likely want to tweak:

- **Color**: `discord.Color.from_rgb(0, 255, 120)` — try red/gold for more urgency,
  or rotate colors randomly per call
- **Title text**: currently `"🚨 NEW CALL: {name} ({symbol}) 🚨"` — make it louder,
  add your server's branding/emoji
- **Description**: currently just market cap — you could add a call-to-action line,
  a countdown, or a "first 10 people to react get X" mechanic
- **Add a ping**: have it `@here` or ping a "Call Alerts" role when it posts, so
  people get notified instantly
- **Add reactions**: auto-react with 🚀 or 🔥 right after sending, so the embed
  looks "hot" the moment it lands
- **Restrict who can trigger it**: right now anyone who pastes a CA triggers a
  call. If you only want yourself/mods to be able to do it, we can gate it
  behind a role check or switch to a `/call` command instead of open chat
  detection.

## Limiting it to specific channels

Set `CALL_CHANNEL_IDS` in `.env` to a comma-separated list of channel IDs
(right-click a channel in Discord with Developer Mode on -> Copy Channel ID)
if you only want this behavior in one "calls" channel instead of your whole server.

## Notes

- DexScreener's public API is free and requires no API key, but it's a simple
  9-endpoint API — no historical data, no guaranteed high rate limits. Fine for
  this use case, just don't hammer it with huge volume.
- Market cap numbers come directly from DexScreener's calculation, which uses
  circulating supply where available. For very new/illiquid pump.fun tokens,
  numbers can be noisy in the first few minutes after launch.
