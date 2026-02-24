from bot.types import Side
from bot.strategy import SignalType, ThreeStreakReversalStrategy


def test_signal_on_three_and_four_only():
    s = ThreeStreakReversalStrategy()
    s.ingest_result(Side.DOWN)
    s.ingest_result(Side.DOWN)
    assert s.signal_for_next_round().signal_type == SignalType.NONE

    s.ingest_result(Side.DOWN)
    sig3 = s.signal_for_next_round()
    assert sig3.signal_type == SignalType.ENTRY
    assert sig3.side == Side.UP

    s.ingest_result(Side.DOWN)
    sig4 = s.signal_for_next_round()
    assert sig4.signal_type == SignalType.ENTRY
    assert sig4.side == Side.UP

    s.ingest_result(Side.DOWN)
    assert s.signal_for_next_round().signal_type == SignalType.NONE


def test_streak_reset_then_new_pattern():
    s = ThreeStreakReversalStrategy()
    for _ in range(5):
        s.ingest_result(Side.DOWN)
    s.ingest_result(Side.UP)
    s.ingest_result(Side.UP)
    assert s.signal_for_next_round().signal_type == SignalType.NONE
    s.ingest_result(Side.UP)
    sig = s.signal_for_next_round()
    assert sig.signal_type == SignalType.ENTRY
    assert sig.side == Side.DOWN
