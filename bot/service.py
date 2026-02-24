from __future__ import annotations

import asyncio
from dataclasses import dataclass

from aiogram import Bot
from sqlalchemy import select

from bot.db import DB, RoundResult, Trade, TradeStatus
from bot.types import Side
from bot.execution import ExecutionConfig, PaperExecutor
from bot.polymarket import PolymarketClient
from bot.strategy import ThreeStreakReversalStrategy


@dataclass
class RuntimeConfig:
    size_usd: float
    max_price: float


class StrategyService:
    def __init__(self, db: DB, client: PolymarketClient, bot: Bot, chat_id: int, poll_interval_sec: int, runtime_cfg: RuntimeConfig):
        self.db = db
        self.client = client
        self.bot = bot
        self.chat_id = chat_id
        self.poll_interval_sec = poll_interval_sec
        self.runtime_cfg = runtime_cfg
        self.strategy = ThreeStreakReversalStrategy()
        self.executor = PaperExecutor()
        self._running = False

    async def bootstrap(self) -> None:
        rounds = await self.client.fetch_rounds()
        for rnd in rounds:
            if rnd.resolved and rnd.result:
                self.strategy.ingest_result(rnd.result)

    async def loop(self) -> None:
        self._running = True
        while self._running:
            try:
                await self.tick()
            except Exception as exc:  # noqa: BLE001
                await self.bot.send_message(self.chat_id, f"Engine error: {exc}")
            await asyncio.sleep(self.poll_interval_sec)

    async def stop(self) -> None:
        self._running = False

    async def tick(self) -> None:
        rounds = await self.client.fetch_rounds()
        async with self.db.session() as session:
            known = {r.market_id for r in (await session.execute(select(RoundResult.market_id))).all()}
            for rnd in rounds:
                if rnd.market_id in known or not rnd.resolved or not rnd.result:
                    continue
                session.add(RoundResult(market_id=rnd.market_id, ended_at=rnd.end_ts, result=rnd.result))
                self.strategy.ingest_result(rnd.result)
            await session.commit()

        signal = self.strategy.signal_for_next_round()
        if signal.side is None:
            return

        upcoming = next((r for r in rounds if not r.resolved), None)
        if not upcoming:
            return

        token = upcoming.up_token_id if signal.side == Side.UP else upcoming.down_token_id
        price = await self.client.token_best_ask(token)

        fill = await self.executor.try_fill(
            side=signal.side,
            live_price=price,
            cfg=ExecutionConfig(size_usd=self.runtime_cfg.size_usd, max_price=self.runtime_cfg.max_price),
        )

        async with self.db.session() as session:
            trade = Trade(
                market_id=upcoming.market_id,
                side=signal.side,
                size_usd=self.runtime_cfg.size_usd,
                entry_price=fill.price,
                max_entry_price=self.runtime_cfg.max_price,
                status=TradeStatus.FILLED if fill.filled else TradeStatus.SKIPPED,
                reason=fill.reason,
            )
            session.add(trade)
            await session.commit()

        await self.bot.send_message(
            self.chat_id,
            f"Signal: {signal.side.value} | Ask={price:.3f} | max={self.runtime_cfg.max_price:.3f} | {fill.reason}",
        )
