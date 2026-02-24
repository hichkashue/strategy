from dataclasses import dataclass
from enum import Enum

from bot.types import Side


class SignalType(str, Enum):
    NONE = "NONE"
    ENTRY = "ENTRY"


@dataclass
class Signal:
    side: Side | None = None
    signal_type: SignalType = SignalType.NONE
    note: str = ""


@dataclass
class StrategyState:
    run_side: Side | None = None
    run_length: int = 0


class ThreeStreakReversalStrategy:
    """
    Rules:
    - After exactly 3 consecutive same results: enter opposite on next round.
    - If 4th is still same: one more opposite entry on next round.
    - If reaches 5 same in a row: stop entries until streak breaks.
    """

    def __init__(self) -> None:
        self.state = StrategyState()

    def ingest_result(self, result: Side) -> None:
        if self.state.run_side == result:
            self.state.run_length += 1
        else:
            self.state.run_side = result
            self.state.run_length = 1

    def signal_for_next_round(self) -> Signal:
        side = self.state.run_side
        length = self.state.run_length
        if side is None:
            return Signal()
        if length in (3, 4):
            return Signal(
                side=Side.DOWN if side == Side.UP else Side.UP,
                signal_type=SignalType.ENTRY,
                note=f"Detected {length}x {side.value}; entering opposite",
            )
        return Signal()
