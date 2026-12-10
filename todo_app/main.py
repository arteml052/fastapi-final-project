"""A small ToDo REST API backed by SQLite."""

from __future__ import annotations

import os
import sqlite3
from contextlib import asynccontextmanager
from pathlib import Path
from typing import Annotated

from fastapi import FastAPI, HTTPException, Response, status
from pydantic import BaseModel, Field


def database_path() -> Path:
    """Return the configured database location and create its parent directory."""
    default_path = Path(__file__).parent / "data" / "todo.db"
    path = Path(os.getenv("DATABASE_PATH", str(default_path)))
    path.parent.mkdir(parents=True, exist_ok=True)
    return path


def get_connection() -> sqlite3.Connection:
    connection = sqlite3.connect(database_path())
    connection.row_factory = sqlite3.Row
    return connection


def init_db() -> None:
    """Create the tasks table when the service starts for the first time."""
    with get_connection() as connection:
        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS items (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                description TEXT,
                completed INTEGER NOT NULL DEFAULT 0 CHECK (completed IN (0, 1)),
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            )
            """
        )


@asynccontextmanager
async def lifespan(_: FastAPI):
    init_db()
    yield


app = FastAPI(
    title="Artem's ToDo API",
    description="CRUD service for tasks with persistent SQLite storage.",
    version="1.0.0",
    lifespan=lifespan,
)


class ItemCreate(BaseModel):
    title: Annotated[str, Field(min_length=1, max_length=200)]
    description: Annotated[str | None, Field(max_length=2_000)] = None
    completed: bool = False


class ItemUpdate(BaseModel):
    title: Annotated[str | None, Field(min_length=1, max_length=200)] = None
    description: Annotated[str | None, Field(max_length=2_000)] = None
    completed: bool | None = None


class Item(BaseModel):
    id: int
    title: str
    description: str | None
    completed: bool
    created_at: str
    updated_at: str


def row_to_item(row: sqlite3.Row) -> Item:
    return Item(
        id=row["id"],
        title=row["title"],
        description=row["description"],
        completed=bool(row["completed"]),
        created_at=row["created_at"],
        updated_at=row["updated_at"],
    )


def get_item_or_404(item_id: int) -> Item:
    with get_connection() as connection:
        row = connection.execute(
            "SELECT * FROM items WHERE id = ?", (item_id,)
        ).fetchone()
    if row is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Task not found")
    return row_to_item(row)


@app.get("/health", tags=["service"])
def healthcheck() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/items", response_model=Item, status_code=status.HTTP_201_CREATED, tags=["items"])
def create_item(item: ItemCreate) -> Item:
    with get_connection() as connection:
        cursor = connection.execute(
            "INSERT INTO items (title, description, completed) VALUES (?, ?, ?)",
            (item.title, item.description, int(item.completed)),
        )
        row = connection.execute(
            "SELECT * FROM items WHERE id = ?", (cursor.lastrowid,)
        ).fetchone()
    return row_to_item(row)


@app.get("/items", response_model=list[Item], tags=["items"])
def list_items() -> list[Item]:
    with get_connection() as connection:
        rows = connection.execute("SELECT * FROM items ORDER BY id").fetchall()
    return [row_to_item(row) for row in rows]


@app.get("/items/{item_id}", response_model=Item, tags=["items"])
def read_item(item_id: int) -> Item:
    return get_item_or_404(item_id)


@app.put("/items/{item_id}", response_model=Item, tags=["items"])
def update_item(item_id: int, item: ItemUpdate) -> Item:
    values = item.model_dump(exclude_unset=True)
    if not values:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Provide at least one field to update",
        )

    get_item_or_404(item_id)
    assignments = ", ".join(f"{column} = ?" for column in values)
    parameters = [int(value) if column == "completed" else value for column, value in values.items()]
    parameters.append(item_id)
    with get_connection() as connection:
        connection.execute(
            f"UPDATE items SET {assignments}, updated_at = CURRENT_TIMESTAMP WHERE id = ?",
            parameters,
        )
    return get_item_or_404(item_id)


@app.delete("/items/{item_id}", status_code=status.HTTP_204_NO_CONTENT, tags=["items"])
def delete_item(item_id: int) -> Response:
    get_item_or_404(item_id)
    with get_connection() as connection:
        connection.execute("DELETE FROM items WHERE id = ?", (item_id,))
    return Response(status_code=status.HTTP_204_NO_CONTENT)
