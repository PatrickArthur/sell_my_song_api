# app/routers/subscribe.py
from fastapi import APIRouter, Depends, HTTPException, Request
from pydantic import BaseModel, EmailStr
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db import get_session
from app.models.subscriber import Subscriber

router = APIRouter(prefix="/api", tags=["subscribe"])

class SubscribeIn(BaseModel):
    email: EmailStr

@router.post("/subscribe")
async def subscribe(
    payload: SubscribeIn,
    request: Request,
    db: AsyncSession = Depends(get_session),
):
    # Idempotent: if already exists, return OK
    exists = await db.scalar(select(Subscriber).where(Subscriber.email == payload.email))
    if exists:
        return {"ok": True, "message": "Already subscribed"}

    sub = Subscriber(
        email=payload.email,
        consent_ip=(request.client.host if request.client else None),
        user_agent=request.headers.get("user-agent"),
    )
    db.add(sub)
    await db.flush()  # get sub.id
    return {"ok": True, "id": sub.id}
