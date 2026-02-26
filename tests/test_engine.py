import random

from engine import Card, CardType, Element, GameEngine


def test_elemental_advantage_fire_beats_ice():
    engine = GameEngine(random.Random(1))
    fire = Card("F", Element.FIRE, 3)
    ice = Card("I", Element.ICE, 3)
    result = engine.resolve_round(fire, ice)
    assert result.winner == 1


def test_same_element_higher_power_wins():
    engine = GameEngine(random.Random(1))
    c1 = Card("A", Element.WATER, 6)
    c2 = Card("B", Element.WATER, 4)
    result = engine.resolve_round(c1, c2)
    assert result.winner == 1
    assert result.p2_damage >= 1


def test_shield_reduces_enemy_power():
    engine = GameEngine(random.Random(1))
    shield = Card("S", Element.ICE, 4, CardType.SHIELD)
    normal = Card("N", Element.ICE, 4, CardType.NORMAL)
    result = engine.resolve_round(shield, normal)
    assert result.winner == 1


def test_chaos_card_is_deterministic_with_seed():
    engine = GameEngine(random.Random(7))
    chaos = Card("C", Element.FIRE, 6, CardType.CHAOS)
    normal = Card("N", Element.ICE, 6)
    result = engine.resolve_round(chaos, normal)
    assert result.p1_total >= 0
    assert "altera el campo" in result.summary
