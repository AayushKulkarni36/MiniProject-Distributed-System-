from server.game_manager import resolve_round
from server.models import Move, RoundResult


def test_rock_beats_scissors():
    assert resolve_round(Move.ROCK, Move.SCISSORS) == RoundResult.WIN


def test_scissors_beats_paper():
    assert resolve_round(Move.SCISSORS, Move.PAPER) == RoundResult.WIN


def test_paper_beats_rock():
    assert resolve_round(Move.PAPER, Move.ROCK) == RoundResult.WIN


def test_scissors_loses_to_rock():
    assert resolve_round(Move.SCISSORS, Move.ROCK) == RoundResult.LOSE


def test_paper_loses_to_scissors():
    assert resolve_round(Move.PAPER, Move.SCISSORS) == RoundResult.LOSE


def test_rock_loses_to_paper():
    assert resolve_round(Move.ROCK, Move.PAPER) == RoundResult.LOSE


def test_rock_draws_rock():
    assert resolve_round(Move.ROCK, Move.ROCK) == RoundResult.DRAW


def test_paper_draws_paper():
    assert resolve_round(Move.PAPER, Move.PAPER) == RoundResult.DRAW


def test_scissors_draws_scissors():
    assert resolve_round(Move.SCISSORS, Move.SCISSORS) == RoundResult.DRAW


def test_all_nine_combinations():
    expected = {
        (Move.ROCK, Move.ROCK): RoundResult.DRAW,
        (Move.ROCK, Move.PAPER): RoundResult.LOSE,
        (Move.ROCK, Move.SCISSORS): RoundResult.WIN,
        (Move.PAPER, Move.ROCK): RoundResult.WIN,
        (Move.PAPER, Move.PAPER): RoundResult.DRAW,
        (Move.PAPER, Move.SCISSORS): RoundResult.LOSE,
        (Move.SCISSORS, Move.ROCK): RoundResult.LOSE,
        (Move.SCISSORS, Move.PAPER): RoundResult.WIN,
        (Move.SCISSORS, Move.SCISSORS): RoundResult.DRAW,
    }
    for (a, b), result in expected.items():
        assert resolve_round(a, b) == result, f"{a} vs {b}: expected {result}"
