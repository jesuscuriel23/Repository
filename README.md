# Cartas Elementales Web (offline)

Juego de cartas elemental para navegador con dos modos:

- **Multijugador local** (dos jugadores en la misma computadora).
- **Jugador vs CPU**.

## 🚀 Inicio rápido (lo más fácil)

### Opción 1 (recomendada)

```bash
python3 start.py
```

Te mostrará un menú para:

1. Abrir el juego web automáticamente.
2. Jugar en consola.

### Opción 2 (script ejecutable)

```bash
./start.sh
```

## Si quieres abrir solo el sitio web

```bash
python3 -m http.server 8000
```

Luego abre:

- http://localhost:8000/index.html

## Reglas base

- 🔥 Fuego vence a ❄️ Hielo.
- 💧 Agua vence a 🔥 Fuego.
- ❄️ Hielo vence a 💧 Agua.
- La ventaja elemental otorga **+2 poder**.
- Cada jugador inicia con **20 de vida** y una mano de **5 cartas**.
- En cada ronda ambos juegan 1 carta y luego roban 1 nueva.
- Si ambos tienen el mismo total, ambos reciben 1 daño.

## Mecánicas extra

- **normal**: sin efecto.
- **berserker**: +2 si no tiene ventaja elemental directa.
- **escudo**: -1 al poder rival.
- **vampirica**: cura 1 vida al ganar la ronda.
- **caos**: modifica poder aleatoriamente entre -2 y +2.

## Archivos principales

- `start.py`: iniciador guiado del juego.
- `index.html`: estructura visual del juego.
- `styles.css`: interfaz, layout y estilos de cartas.
- `webgame.js`: lógica de juego, turnos, IA de CPU y resolución de ronda.
- `game.py`: modo de juego por consola.
