# Callbot

A small Discord bot that spots Solana token addresses in chat and replies with a summary card
(name, symbol, logo, market cap) fetched from the public DexScreener API.

*Informational only: the bot never trades, holds funds or gives financial advice.*

## How it works

1. A user pastes a Solana token address in a channel (no command needed).
2. The bot detects it with a base58 regular expression (32 to 44 characters).
3. It queries DexScreener and keeps the pair with the highest liquidity.
4. If a token is found, it posts a Discord embed with the token's logo and market cap.
   If the string is not a real token (regex false positive), it stays silent.

**Stack**: Python, `discord.py`, `aiohttp` (async HTTP), `python-dotenv`, Docker.

## Setup

### 1. Create the Discord application
1. Open https://discord.com/developers/applications and create an application.
2. In the **Bot** tab, add a bot and enable **Message Content Intent**
   (required to read message text).
3. Copy the bot token.

### 2. Invite the bot
In **OAuth2 → URL Generator**, select the `bot` scope and the permissions
`View Channels`, `Send Messages`, `Embed Links` and `Read Message History`,
then open the generated URL.

### 3. Run it
```bash
pip install -r requirements.txt
cp .env.example .env      # then paste the token into .env
python bot.py
```

Or with Docker:
```bash
docker build -t callbot .
docker run --env-file .env callbot
```

## Configuration

| Variable | Required | Meaning |
|---|---|---|
| `DISCORD_BOT_TOKEN` | yes | Bot token from the Discord developer portal |
| `CALL_CHANNEL_IDS` | no | Comma-separated channel IDs to listen to; blank means all channels |

The embed layout lives in `build_call_embed()` in `bot.py`.

## Notes

- DexScreener's public API is free and needs no key, but has rate limits: fine for chat-scale use.
- Market caps come from DexScreener and can be noisy for very new or illiquid tokens.
