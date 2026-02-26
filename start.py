from __future__ import annotations

import threading
import webbrowser
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler

from game import main as cli_main


PORT = 8000


def run_web_mode() -> None:
    server = ThreadingHTTPServer(("127.0.0.1", PORT), SimpleHTTPRequestHandler)
    url = f"http://127.0.0.1:{PORT}/index.html"

    print("\nIniciando modo web...")
    print(f"Abre esta URL si no se abre sola: {url}")
    print("Presiona Ctrl+C para cerrar el servidor.\n")

    threading.Timer(0.8, lambda: webbrowser.open(url)).start()

    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nServidor detenido.")
    finally:
        server.server_close()


def main() -> None:
    print("=== Iniciador de Cartas Elementales ===")
    print("1) Jugar en navegador (recomendado)")
    print("2) Jugar en consola")

    while True:
        choice = input("Elige una opcion (1/2): ").strip()
        if choice == "1":
            run_web_mode()
            return
        if choice == "2":
            cli_main()
            return
        print("Opcion invalida.")


if __name__ == "__main__":
    main()
