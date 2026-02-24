from __future__ import annotations

import asyncio

from aiogram import Bot, Dispatcher, F
from aiogram.filters import Command
from aiogram.types import Message

from bot.config import settings
from bot.db import DB
from bot.polymarket import PolymarketClient
from bot.service import RuntimeConfig, StrategyService


def guard_chat(message: Message) -> bool:
    return bool(message.chat and message.chat.id == settings.allowed_chat_id)


async def run() -> None:
    db = DB(settings.sqlite_path)
    await db.init()

    bot = Bot(settings.telegram_token)
    dp = Dispatcher()

    runtime_cfg = RuntimeConfig(size_usd=settings.default_order_usd, max_price=settings.default_max_entry_price)
    service = StrategyService(
        db=db,
        client=PolymarketClient(settings.event_slug),
        bot=bot,
        chat_id=settings.allowed_chat_id,
        poll_interval_sec=settings.poll_interval_sec,
        runtime_cfg=runtime_cfg,
    )

    engine_task: asyncio.Task | None = None

    @dp.message(Command("startbot"))
    async def startbot(message: Message) -> None:
        nonlocal engine_task
        if not guard_chat(message):
            return
        if engine_task and not engine_task.done():
            await message.answer("ربات در حال اجراست.")
            return
        await service.bootstrap()
        engine_task = asyncio.create_task(service.loop())
        await message.answer("✅ ربات اجرا شد (paper mode).")

    @dp.message(Command("stopbot"))
    async def stopbot(message: Message) -> None:
        if not guard_chat(message):
            return
        await service.stop()
        await message.answer("⏹️ ربات متوقف شد.")

    @dp.message(Command("setsize"))
    async def setsize(message: Message) -> None:
        if not guard_chat(message):
            return
        try:
            runtime_cfg.size_usd = float(message.text.split()[1])
            await message.answer(f"حجم هر معامله روی {runtime_cfg.size_usd}$ تنظیم شد.")
        except Exception:
            await message.answer("فرمت درست: /setsize 10")

    @dp.message(Command("setprice"))
    async def setprice(message: Message) -> None:
        if not guard_chat(message):
            return
        try:
            runtime_cfg.max_price = float(message.text.split()[1])
            await message.answer(f"حداکثر قیمت ورود روی {runtime_cfg.max_price}$ تنظیم شد.")
        except Exception:
            await message.answer("فرمت درست: /setprice 0.40")

    @dp.message(Command("stats"))
    async def stats(message: Message) -> None:
        if not guard_chat(message):
            return
        st = await db.stats()
        await message.answer(
            f"Trades={st['total_trades']} | Resolved={st['resolved_trades']} | Wins={st['wins']} | WinRate={st['win_rate']:.1f}% | PnL={st['pnl_usd']:.2f}$"
        )

    @dp.message(F.text == "/help")
    async def help_command(message: Message) -> None:
        if not guard_chat(message):
            return
        await message.answer(
            "Commands:\n"
            "/startbot - run engine\n"
            "/stopbot - stop engine\n"
            "/setsize 10\n"
            "/setprice 0.40\n"
            "/stats"
        )

    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(run())
