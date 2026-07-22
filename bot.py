import os
import re
import discord
import aiohttp
from discord.ext import commands
from dotenv import load_dotenv

load_dotenv()

TOKEN = os.getenv("DISCORD_BOT_TOKEN")
CALL_CHANNEL_IDS = os.getenv("CALL_CHANNEL_IDS", "")  # comma-separated channel IDs, blank = all channels
ALLOWED_CHANNEL_IDS = {int(c) for c in CALL_CHANNEL_IDS.split(",") if c.strip()}

# Solana contract addresses are base58, typically 32-44 characters
SOLANA_CA_REGEX = re.compile(r"\b[1-9A-HJ-NP-Za-km-z]{32,44}\b")

DEXSCREENER_URL = "https://api.dexscreener.com/latest/dex/tokens/{}"

intents = discord.Intents.default()
intents.message_content = True

bot = commands.Bot(command_prefix="!", intents=intents)


def format_market_cap(value):
    """Turn a raw number into a punchy short form: 1234567 -> $1.23M"""
    if value is None:
        return "Unknown"
    value = float(value)
    if value >= 1_000_000_000:
        return f"${value / 1_000_000_000:.2f}B"
    if value >= 1_000_000:
        return f"${value / 1_000_000:.2f}M"
    if value >= 1_000:
        return f"${value / 1_000:.1f}K"
    return f"${value:.0f}"


async def fetch_token_data(session, address):
    """Query DexScreener for the best (highest liquidity) pair for a given token address."""
    async with session.get(DEXSCREENER_URL.format(address)) as resp:
        if resp.status != 200:
            return None
        data = await resp.json()

    pairs = data.get("pairs") or []
    if not pairs:
        return None

    # Prefer the pair with the highest liquidity if multiple exist (e.g. multiple DEX pools)
    pairs.sort(key=lambda p: (p.get("liquidity") or {}).get("usd", 0), reverse=True)
    best = pairs[0]

    return {
        "name": best.get("baseToken", {}).get("name", "Unknown Token"),
        "symbol": best.get("baseToken", {}).get("symbol", ""),
        "market_cap": best.get("marketCap"),
        "price_usd": best.get("priceUsd"),
        "image_url": (best.get("info") or {}).get("imageUrl"),
        "url": best.get("url"),
        "address": address,
    }


def build_call_embed(token):
    """Build the hype-style embed. Customize colors/text/fields here."""
    mc = format_market_cap(token["market_cap"])

    embed = discord.Embed(
        title=f"🚨 NEW CALL: {token['name']} (${token['symbol']}) 🚨",
        description=f"## 💰 Market Cap: **{mc}**",
        color=discord.Color.from_rgb(0, 255, 120),  # bright green, adjust to taste
        url=token.get("url"),
    )

    if token.get("image_url"):
        embed.set_image(url=token["image_url"])

    embed.set_footer(text=f"CA: {token['address']}")

    return embed


@bot.event
async def on_ready():
    print(f"Logged in as {bot.user}")


@bot.event
async def on_message(message):
    print(f"[MSG] #{message.channel.id} {message.author}: {message.content[:80]}")
    if message.author.bot:
        return

    # If channel restriction is set, only react in those channels
    if ALLOWED_CHANNEL_IDS and message.channel.id not in ALLOWED_CHANNEL_IDS:
        print(f"[SKIP] channel {message.channel.id} not in {ALLOWED_CHANNEL_IDS}")
        await bot.process_commands(message)
        return

    matches = SOLANA_CA_REGEX.findall(message.content)
    if matches:
        async with aiohttp.ClientSession() as session:
            for address in matches:
                token = await fetch_token_data(session, address)
                if token:
                    embed = build_call_embed(token)
                    await message.channel.send(embed=embed)
                # If token is None, we silently skip -- avoids spamming "not found"
                # errors when random 32-44 char strings aren't actually a token CA.

    await bot.process_commands(message)


if __name__ == "__main__":
    if not TOKEN:
        raise RuntimeError("DISCORD_BOT_TOKEN not set. Add it to your .env file.")
    bot.run(TOKEN)
