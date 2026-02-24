from __future__ import annotations

from dataclasses import dataclass

from bot.types import Side


@dataclass
class ExecutionConfig:
    size_usd: float
    max_price: float


@dataclass
class ExecutionResult:
    filled: bool
    price: float
    reason: str


class PaperExecutor:
    async def try_fill(self, side: Side, live_price: float, cfg: ExecutionConfig) -> ExecutionResult:
        if live_price <= cfg.max_price:
            return ExecutionResult(True, live_price, "filled in paper mode")
        return ExecutionResult(False, live_price, "price never reached target")


class LiveExecutor:
    """
    Placeholder for real trading execution.
    In production, use Polymarket CLOB signed order flow:
    1) derive/provide API creds from wallet signature
    2) build EIP-712 order
    3) submit signed order to CLOB endpoint
    """

    async def try_fill(self, side: Side, live_price: float, cfg: ExecutionConfig) -> ExecutionResult:
        raise NotImplementedError("Live mode is scaffolded but intentionally disabled in this starter.")
