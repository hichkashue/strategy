from __future__ import annotations

from datetime import datetime
from enum import Enum

from bot.types import Side
from sqlalchemy import DateTime, Enum as SAEnum, Float, Integer, String, select
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column


class Base(DeclarativeBase):
    pass


class TradeStatus(str, Enum):
    FILLED = "FILLED"
    SKIPPED = "SKIPPED"
    LOST = "LOST"
    WON = "WON"
    OPEN = "OPEN"


class RoundResult(Base):
    __tablename__ = "round_results"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    market_id: Mapped[str] = mapped_column(String(128), unique=True)
    ended_at: Mapped[datetime] = mapped_column(DateTime)
    result: Mapped[Side] = mapped_column(SAEnum(Side))


class Trade(Base):
    __tablename__ = "trades"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    market_id: Mapped[str] = mapped_column(String(128), index=True)
    side: Mapped[Side] = mapped_column(SAEnum(Side))
    size_usd: Mapped[float] = mapped_column(Float)
    entry_price: Mapped[float] = mapped_column(Float)
    max_entry_price: Mapped[float] = mapped_column(Float)
    status: Mapped[TradeStatus] = mapped_column(SAEnum(TradeStatus), default=TradeStatus.OPEN)
    pnl_usd: Mapped[float] = mapped_column(Float, default=0.0)
    reason: Mapped[str] = mapped_column(String(255), default="")
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)


class DB:
    def __init__(self, sqlite_path: str):
        self.engine = create_async_engine(f"sqlite+aiosqlite:///{sqlite_path}", future=True)
        self.session_factory = async_sessionmaker(self.engine, expire_on_commit=False)

    async def init(self) -> None:
        async with self.engine.begin() as conn:
            await conn.run_sync(Base.metadata.create_all)

    def session(self) -> AsyncSession:
        return self.session_factory()

    async def stats(self) -> dict[str, float | int]:
        async with self.session() as session:
            rows = (await session.execute(select(Trade))).scalars().all()
        total = len(rows)
        filled = [r for r in rows if r.status in {TradeStatus.WON, TradeStatus.LOST, TradeStatus.FILLED}]
        wins = len([r for r in rows if r.status == TradeStatus.WON])
        pnl = sum(r.pnl_usd for r in rows)
        win_rate = (wins / len(filled) * 100.0) if filled else 0.0
        return {"total_trades": total, "resolved_trades": len(filled), "wins": wins, "win_rate": win_rate, "pnl_usd": pnl}
