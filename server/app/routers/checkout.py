# server/app/routers/checkout.py
from fastapi import APIRouter, HTTPException, Depends
from app.config import settings
from app.services.stripe_svc import StripeService
from app.services.tokens import TokenService

router = APIRouter(prefix="/api", tags=["checkout"])

def get_stripe() -> StripeService:
    return StripeService(settings.stripe_secret_key)

def get_tokens() -> TokenService:
    return TokenService(settings.stripe_secret_key)

@router.post("/create-checkout-session")
def create_checkout_session(stripe: StripeService = Depends(get_stripe)):
    try:
        session = stripe.create_checkout_session(
            price_id=settings.stripe_price_id,
            success_url=f"{settings.base_url}/success?session_id={{CHECKOUT_SESSION_ID}}",
            cancel_url=f"{settings.base_url}/cancel",
        )
        return {"id": session.id, "url": session.url}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.get("/claim")
def claim_download_token(
    session_id: str,
    stripe: StripeService = Depends(get_stripe),
    tokens: TokenService = Depends(get_tokens),
):
    try:
        s = stripe.retrieve_session(session_id)
        if getattr(s, "payment_status", None) != "paid":
            raise HTTPException(status_code=402, detail="Payment not settled yet.")
        token = tokens.sign({"sid": s.id})
        return {"token": token}
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))