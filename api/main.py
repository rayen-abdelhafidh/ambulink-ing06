"""AmbuLink demo API – suivi de flotte d'ambulances (données fictives)."""
import os
from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException
from psycopg.rows import dict_row
from psycopg_pool import ConnectionPool
from pydantic import BaseModel, Field

DATABASE_URL = os.environ["DATABASE_URL"]
pool = ConnectionPool(DATABASE_URL, min_size=1, max_size=10, open=False,
                      kwargs={"row_factory": dict_row})


@asynccontextmanager
async def lifespan(_: FastAPI):
    pool.open(wait=True, timeout=30)
    yield
    pool.close()


app = FastAPI(title="AmbuLink API (démo ING-06)", version="0.1.0", lifespan=lifespan)


class Position(BaseModel):
    lat: float = Field(ge=-90, le=90)
    lon: float = Field(ge=-180, le=180)


class StatusUpdate(BaseModel):
    status: str = Field(pattern="^(disponible|en_mission|hors_service)$")


@app.get("/health")
def health():
    """Liveness + readiness : vérifie aussi la connexion à la base."""
    try:
        with pool.connection() as conn:
            conn.execute("SELECT 1")
        return {"status": "ok", "db": "ok"}
    except Exception:
        raise HTTPException(503, "database unavailable")


@app.get("/ambulances")
def list_ambulances(status: str | None = None):
    q = "SELECT id, plate, status, lat, lon, updated_at FROM ambulances"
    args: tuple = ()
    if status:
        q += " WHERE status = %s"
        args = (status,)
    with pool.connection() as conn:
        return conn.execute(q + " ORDER BY id", args).fetchall()


@app.get("/ambulances/{amb_id}")
def get_ambulance(amb_id: int):
    with pool.connection() as conn:
        row = conn.execute("SELECT * FROM ambulances WHERE id = %s", (amb_id,)).fetchone()
    if not row:
        raise HTTPException(404, "ambulance not found")
    return row


@app.put("/ambulances/{amb_id}/position")
def update_position(amb_id: int, pos: Position):
    with pool.connection() as conn:
        row = conn.execute(
            "UPDATE ambulances SET lat=%s, lon=%s, updated_at=now() WHERE id=%s RETURNING *",
            (pos.lat, pos.lon, amb_id)).fetchone()
    if not row:
        raise HTTPException(404, "ambulance not found")
    return row


@app.put("/ambulances/{amb_id}/status")
def update_status(amb_id: int, body: StatusUpdate):
    with pool.connection() as conn:
        row = conn.execute(
            "UPDATE ambulances SET status=%s, updated_at=now() WHERE id=%s RETURNING *",
            (body.status, amb_id)).fetchone()
    if not row:
        raise HTTPException(404, "ambulance not found")
    return row
