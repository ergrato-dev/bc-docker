import os
from pathlib import Path

from fastapi import FastAPI

app = FastAPI()
SEAL = Path("/app/seal.txt").read_text().strip()

# TODO 14: cambia "biblioteca-api", BOOKS y la ruta /books por los de tu dominio
BOOKS = [
    {"id": 1, "title": "Cien años de soledad"},
    {"id": 2, "title": "La vorágine"},
]


@app.get("/")
def read_root() -> dict[str, str]:
    return {"name": "biblioteca-api", "version": os.environ["APP_VERSION"], "seal": SEAL}


@app.get("/health")
def read_health() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/books")
def list_books() -> list[dict[str, int | str]]:
    return BOOKS
