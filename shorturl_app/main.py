"""A URL-shortening API backed by SQLite."""

from __future__ import annotations

import os
import secrets
import sqlite3
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI, HTTPException, Request, status
from fastapi.responses import RedirectResponse
from pydantic import AnyHttpUrl, BaseModel


def database_path() -> Path:
    """Return the configured database location and create its parent directory."""
    default_path = Path(__file__).parent / "data" / "shorturl.db"
    path = Path(os.getenv("DATABASE_PATH", str(default_path)))
    path.parent.mkdir(parents=True, exist_ok=True)
    return path


def get_connection() -> sqlite3.Connection:
    connection = sqlite3.connect(database_path())
    connection.row_factory = sqlite3.Row
    return connection


def init_db() -> None:
    """Create the shortened-links table when the service starts for the first time."""
    with get_connection() as connection:
        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS links (
                short_id TEXT PRIMARY KEY,
                full_url TEXT NOT NULL,
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                redirect_count INTEGER NOT NULL DEFAULT 0
            )
            """
        )


@asynccontextmanager
async def lifespan(_: FastAPI):
    init_db()
    yield


app = FastAPI(
    title="Artem's Short URL API",
    description="Creates short links and stores them in SQLite.",
    version="1.0.0",
    lifespan=lifespan,
)


class ShortenRequest(BaseModel):
    url: AnyHttpUrl


class ShortenedLink(BaseModel):
    short_id: str
    full_url: str
    short_url: str


class LinkStats(BaseModel):
    short_id: str
    full_url: str
    created_at: str
    redirect_count: int


def build_short_url(request: Request, short_id: str) -> str:
    return str(request.base_url).rstrip("/") + f"/{short_id}"


def find_link_or_404(short_id: str) -> sqlite3.Row:
    with get_connection() as connection:
        row = connection.execute(
            "SELECT * FROM links WHERE short_id = ?", (short_id,)
        ).fetchone()
    if row is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Short link not found")
    return row


def new_short_id() -> str:
    """Use URL-safe random identifiers; a primary-key collision is retried by the caller."""
    return secrets.token_urlsafe(5)


@app.get("/health", tags=["service"])
def healthcheck() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/shorten", response_model=ShortenedLink, status_code=status.HTTP_201_CREATED, tags=["links"])
def shorten_url(payload: ShortenRequest, request: Request) -> ShortenedLink:
    full_url = str(payload.url)
    for _ in range(10):
        short_id = new_short_id()
        try:
            with get_connection() as connection:
                connection.execute(
                    "INSERT INTO links (short_id, full_url) VALUES (?, ?)",
                    (short_id, full_url),
                )
            return ShortenedLink(
                short_id=short_id,
                full_url=full_url,
                short_url=build_short_url(request, short_id),
            )
        except sqlite3.IntegrityError:
            # An extremely unlikely generated-ID collision: try a new value.
            continue
    raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Could not create a short link")


@app.get("/stats/{short_id}", response_model=LinkStats, tags=["links"])
def link_stats(short_id: str) -> LinkStats:
    row = find_link_or_404(short_id)
    return LinkStats(
        short_id=row["short_id"],
        full_url=row["full_url"],
        created_at=row["created_at"],
        redirect_count=row["redirect_count"],
    )


@app.get("/{short_id}", tags=["links"])
def redirect_to_full_url(short_id: str) -> RedirectResponse:
    row = find_link_or_404(short_id)
    with get_connection() as connection:
        connection.execute(
            "UPDATE links SET redirect_count = redirect_count + 1 WHERE short_id = ?",
            (short_id,),
        )
    return RedirectResponse(url=row["full_url"], status_code=status.HTTP_307_TEMPORARY_REDIRECT)
