from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
import random
from typing import Optional


class Element(str, Enum):
    FIRE = "fuego"
    WATER = "agua"
    ICE = "hielo"


ADVANTAGE = {
    Element.FIRE: Element.ICE,
    Element.WATER: Element.FIRE,
    Element.ICE: Element.WATER,
}


class CardType(str, Enum):
    NORMAL = "normal"
    BERSERKER = "berserker"
    SHIELD = "escudo"
    VAMPIRIC = "vampirica"
    CHAOS = "caos"


@dataclass(frozen=True)
class Card:
    name: str
    element: Element
    power: int
    card_type: CardType = CardType.NORMAL


@dataclass
class RoundResult:
    p1_total: int
    p2_total: int
    winner: int  # 0 empate, 1 jugador1, 2 jugador2
    p1_damage: int
    p2_damage: int
    summary: str


@dataclass
class PlayerState:
    name: str
    hp: int = 20
    hand: list[Card] | None = None

    def __post_init__(self) -> None:
        if self.hand is None:
            self.hand = []


CARD_POOL: list[Card] = [
    Card("Chispa", Element.FIRE, 3),
    Card("Llama Viva", Element.FIRE, 5),
    Card("Volcan", Element.FIRE, 7),
    Card("Marea", Element.WATER, 3),
    Card("Tifon", Element.WATER, 5),
    Card("Tsunami", Element.WATER, 7),
    Card("Escarcha", Element.ICE, 3),
    Card("Ventisca", Element.ICE, 5),
    Card("Glaciar", Element.ICE, 7),
    Card("Furia Ignea", Element.FIRE, 4, CardType.BERSERKER),
    Card("Ritual Marino", Element.WATER, 4, CardType.VAMPIRIC),
    Card("Muralla Gelida", Element.ICE, 4, CardType.SHIELD),
    Card("Anomalia", Element.FIRE, 6, CardType.CHAOS),
    Card("Torbellino", Element.WATER, 6, CardType.CHAOS),
    Card("Nucleo Frio", Element.ICE, 6, CardType.CHAOS),
]


def random_card(rng: random.Random) -> Card:
    return rng.choice(CARD_POOL)


class GameEngine:
    def __init__(self, rng: Optional[random.Random] = None) -> None:
        self.rng = rng or random.Random()

    def create_initial_hand(self, size: int = 5) -> list[Card]:
        return [random_card(self.rng) for _ in range(size)]

    def elemental_bonus(self, a: Element, b: Element) -> tuple[int, int, str]:
        if a == b:
            return 0, 0, "Sin ventaja elemental."
        if ADVANTAGE[a] == b:
            return 2, 0, f"{a.value.title()} tiene ventaja sobre {b.value}."
        if ADVANTAGE[b] == a:
            return 0, 2, f"{b.value.title()} tiene ventaja sobre {a.value}."
        return 0, 0, "Sin ventaja elemental."

    def apply_card_type_modifiers(self, c1: Card, c2: Card, p1: int, p2: int) -> tuple[int, int, list[str]]:
        notes: list[str] = []

        # Berserker: +2 si no tiene ventaja elemental.
        if c1.card_type == CardType.BERSERKER and ADVANTAGE[c1.element] != c2.element:
            p1 += 2
            notes.append(f"{c1.name} entra en furia (+2 poder).")
        if c2.card_type == CardType.BERSERKER and ADVANTAGE[c2.element] != c1.element:
            p2 += 2
            notes.append(f"{c2.name} entra en furia (+2 poder).")

        # Shield: -1 poder al rival.
        if c1.card_type == CardType.SHIELD:
            p2 -= 1
            notes.append(f"{c1.name} debilita al rival (-1 poder enemigo).")
        if c2.card_type == CardType.SHIELD:
            p1 -= 1
            notes.append(f"{c2.name} debilita al rival (-1 poder enemigo).")

        # Chaos: poder variable de -2 a +2.
        if c1.card_type == CardType.CHAOS:
            delta = self.rng.randint(-2, 2)
            p1 += delta
            notes.append(f"{c1.name} altera el campo ({delta:+d} poder).")
        if c2.card_type == CardType.CHAOS:
            delta = self.rng.randint(-2, 2)
            p2 += delta
            notes.append(f"{c2.name} altera el campo ({delta:+d} poder).")

        return max(0, p1), max(0, p2), notes

    def resolve_round(self, c1: Card, c2: Card) -> RoundResult:
        p1_total = c1.power
        p2_total = c2.power

        b1, b2, note = self.elemental_bonus(c1.element, c2.element)
        p1_total += b1
        p2_total += b2

        p1_total, p2_total, mods = self.apply_card_type_modifiers(c1, c2, p1_total, p2_total)

        if p1_total > p2_total:
            winner = 1
            diff = p1_total - p2_total
            p2_damage = max(1, diff)
            p1_damage = 0
        elif p2_total > p1_total:
            winner = 2
            diff = p2_total - p1_total
            p1_damage = max(1, diff)
            p2_damage = 0
        else:
            winner = 0
            p1_damage = 1
            p2_damage = 1

        summary_parts = [
            f"{c1.name} ({c1.element.value}, {c1.power}) vs {c2.name} ({c2.element.value}, {c2.power})",
            note,
            *mods,
            f"Totales -> J1: {p1_total} | J2: {p2_total}",
        ]
        if winner == 1:
            summary_parts.append(f"Gana J1. J2 recibe {p2_damage} daño.")
        elif winner == 2:
            summary_parts.append(f"Gana J2. J1 recibe {p1_damage} daño.")
        else:
            summary_parts.append("Empate: ambos reciben 1 daño.")

        return RoundResult(
            p1_total=p1_total,
            p2_total=p2_total,
            winner=winner,
            p1_damage=p1_damage,
            p2_damage=p2_damage,
            summary=" ".join(summary_parts),
        )

    def refill_hand(self, hand: list[Card]) -> None:
        hand.append(random_card(self.rng))


def choose_cpu_card(hand: list[Card], rng: Optional[random.Random] = None) -> int:
    rng = rng or random.Random()
    # Heuristica: escoger carta con mayor valor esperado contra todos los elementos.
    best_idx = 0
    best_score = -10_000
    for idx, card in enumerate(hand):
        expected = card.power
        for e in Element:
            if ADVANTAGE[card.element] == e:
                expected += 0.6
            elif ADVANTAGE[e] == card.element:
                expected -= 0.4
        if card.card_type == CardType.BERSERKER:
            expected += 0.6
        elif card.card_type == CardType.SHIELD:
            expected += 0.5
        elif card.card_type == CardType.CHAOS:
            expected += 0.2
        elif card.card_type == CardType.VAMPIRIC:
            expected += 0.7

        expected += rng.random() * 0.3
        if expected > best_score:
            best_score = expected
            best_idx = idx
    return best_idx
