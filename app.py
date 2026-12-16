import json
import os
from pathlib import Path

from fastapi import FastAPI, HTTPException, Response
from pydantic import BaseModel, Field, StrictInt

from booking import BookingError, BookingService


def load_service():
    path = Path(os.getenv("APP_CONFIG", "examples/config.json"))
    config = json.loads(path.read_text(encoding="utf-8"))
    return BookingService(config["rooms"])


app = FastAPI()
service = load_service()


class BookingRequest(BaseModel):
    id: str = Field(pattern=r"^[A-Za-z0-9_-]+$")
    room: str
    start: StrictInt
    end: StrictInt


@app.post("/bookings", status_code=201)
async def create_booking(request: BookingRequest):
    try:
        service.create(request.id, request.room, request.start, request.end)
    except BookingError as error:
        raise HTTPException(error.status, error.code) from error
    return {"id": request.id}


@app.delete("/bookings/{booking_id}", status_code=204)
async def cancel_booking(booking_id: str):
    try:
        service.cancel(booking_id)
    except BookingError as error:
        raise HTTPException(error.status, error.code) from error
    return Response(status_code=204)


@app.get("/state")
async def get_state():
    return {"active_ids": service.active_ids()}
