import time
from database import init_db, get_videos
from ai_engine import check_connection


CHECK_INTERVAL = 10


def run_worker():
    init_db()

    print("Animation Studio AI - Worker iniciado", flush=True)

    while True:
        try:
            pending = [
                video for video in get_videos()
                if video["status"] == "pending"
            ]

            if not pending:
                print("No hay solicitudes pendientes.", flush=True)

            elif not check_connection():
                print(
                    f"{len(pending)} solicitudes pendientes. "
                    "Esperando conexion con ComfyUI...",
                    flush=True
                )

            else:
                print(
                    "ComfyUI conectado. "
                    "Esperando configuracion del modelo.",
                    flush=True
                )

        except Exception as error:
            print(f"Error del worker: {error}", flush=True)

        time.sleep(CHECK_INTERVAL)


if __name__ == "__main__":
    try:
        run_worker()
    except KeyboardInterrupt:
        print("Worker detenido.")
