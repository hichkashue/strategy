from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime

import aiohttp

from bot.types import Side


@dataclass
class MarketRound:
    market_id: str
    end_ts: datetime
    resolved: bool
    result: Side | None
    up_token_id: str
    down_token_id: str


class PolymarketClient:
    """Read-only Polymarket client (Gamma + CLOB public endpoints)."""

    def __init__(self, event_slug: str) -> None:
        self.event_slug = event_slug

    async def fetch_rounds(self) -> list[MarketRound]:
        url = "https://gamma-api.polymarket.com/markets"
        params = {"event_slug": self.event_slug, "limit": 200}
        async with aiohttp.ClientSession() as session:
            async with session.get(url, params=params, timeout=20) as resp:
                resp.raise_for_status()
                data = await resp.json()

        rounds: list[MarketRound] = []
        for row in data:
            tokens = row.get("tokens", [])
            up = next((t for t in tokens if t.get("outcome", "").upper() == "UP"), None)
            down = next((t for t in tokens if t.get("outcome", "").upper() == "DOWN"), None)
            if not up or not down:
                continue

            winner = (row.get("outcome") or "").upper()
            result = Side.UP if winner == "UP" else Side.DOWN if winner == "DOWN" else None
            rounds.append(
                MarketRound(
                    market_id=str(row["id"]),
                    end_ts=datetime.fromisoformat(row["endDate"].replace("Z", "+00:00")),
                    resolved=result is not None,
                    result=result,
                    up_token_id=str(up["token_id"]),
                    down_token_id=str(down["token_id"]),
                )
            )

        rounds.sort(key=lambda x: x.end_ts)
        return rounds

    async def token_best_ask(self, token_id: str) -> float:
        url = "https://clob.polymarket.com/book"
        async with aiohttp.ClientSession() as session:
            async with session.get(url, params={"token_id": token_id}, timeout=20) as resp:
                resp.raise_for_status()
                book = await resp.json()
        asks = book.get("asks", [])
        if not asks:
            return 1.0
        return float(asks[0]["price"])
