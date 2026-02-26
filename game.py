from __future__ import annotations

from dataclasses import dataclass
import random

from engine import Card, CardType, GameEngine, PlayerState, choose_cpu_card


@dataclass
class GameConfig:
    vs_cpu: bool
    seed: int | None


def print_hand(hand: list[Card]) -> None:
    for i, c in enumerate(hand, start=1):
        extra = ""
        if c.card_type != CardType.NORMAL:
            extra = f" | tipo: {c.card_type.value}"
        print(f"[{i}] {c.name} - {c.element.value} - poder {c.power}{extra}")


def ask_card_index(player: str, hand: list[Card]) -> int:
    while True:
        print(f"\nTurno de {player}. Elige una carta:")
        print_hand(hand)
        raw = input("Numero de carta: ").strip()
        if raw.isdigit():
            idx = int(raw) - 1
            if 0 <= idx < len(hand):
                return idx
        print("Entrada invalida. Intenta de nuevo.")


def parse_mode() -> GameConfig:
    print("=== Cartas Elementales ===")
    print("1) Multijugador local (2 jugadores)")
    print("2) Contra CPU")
    while True:
        mode = input("Selecciona modo (1/2): ").strip()
        if mode in {"1", "2"}:
            break
        print("Modo invalido.")
    seed_raw = input("Semilla aleatoria (opcional, Enter para aleatorio): ").strip()
    seed = int(seed_raw) if seed_raw.isdigit() else None
    return GameConfig(vs_cpu=(mode == "2"), seed=seed)


def main() -> None:
    cfg = parse_mode()
    rng = random.Random(cfg.seed)
    engine = GameEngine(rng)

    p1 = PlayerState("Jugador 1", hp=20, hand=engine.create_initial_hand())
    p2_name = "CPU" if cfg.vs_cpu else "Jugador 2"
    p2 = PlayerState(p2_name, hp=20, hand=engine.create_initial_hand())

    round_no = 1
    print("\nReglas rapidas:")
    print("- Fuego > Hielo, Agua > Fuego, Hielo > Agua (+2 poder por ventaja elemental).")
    print("- Cada ronda juegas 1 carta y robas 1 nueva para mantener mano de 5.")
    print("- Tipos especiales: berserker, escudo, vampirica y caos.")
    print("- Si hay empate, ambos reciben 1 de dano.")

    while p1.hp > 0 and p2.hp > 0:
        print(f"\n===== Ronda {round_no} =====")
        print(f"Vida -> {p1.name}: {p1.hp} | {p2.name}: {p2.hp}")

        i1 = ask_card_index(p1.name, p1.hand)
        c1 = p1.hand.pop(i1)

        if cfg.vs_cpu:
            i2 = choose_cpu_card(p2.hand, rng)
            c2 = p2.hand.pop(i2)
            print(f"CPU juega: {c2.name} ({c2.element.value}, {c2.power})")
        else:
            input("Pasa el turno al Jugador 2 y presiona Enter...")
            i2 = ask_card_index(p2.name, p2.hand)
            c2 = p2.hand.pop(i2)

        result = engine.resolve_round(c1, c2)
        p1.hp -= result.p1_damage
        p2.hp -= result.p2_damage

        # Efecto vampirico: cura 1 al ganador si jugo carta vampirica.
        if result.winner == 1 and c1.card_type == CardType.VAMPIRIC and p1.hp > 0:
            p1.hp += 1
            print("Ritual vampirico de J1: recupera 1 de vida.")
        elif result.winner == 2 and c2.card_type == CardType.VAMPIRIC and p2.hp > 0:
            p2.hp += 1
            print("Ritual vampirico de J2: recupera 1 de vida.")

        print(result.summary)

        engine.refill_hand(p1.hand)
        engine.refill_hand(p2.hand)

        round_no += 1

    print("\n===== Fin de la partida =====")
    if p1.hp > p2.hp:
        print(f"Gana {p1.name} con {p1.hp} de vida restante.")
    elif p2.hp > p1.hp:
        print(f"Gana {p2.name} con {p2.hp} de vida restante.")
    else:
        print("Empate total.")


if __name__ == "__main__":
    main()
