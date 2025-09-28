import os
from fastapi import APIRouter, HTTPException, Depends
from fastapi.responses import FileResponse
from app.config import settings
from app.services.tokens import TokenService

router = APIRouter(prefix="/api", tags=["download"])

def get_tokens() -> TokenService:
    return TokenService(settings.stripe_secret_key)

@router.get("/download")
def download_song(token: str, tokens: TokenService = Depends(get_tokens)):
    try:
        tokens.verify(token)  # could also check one-time use via DB/redis
    except Exception:
        raise HTTPException(status_code=403, detail="Invalid or expired token.")

    if not os.path.exists(settings.file_path):
        raise HTTPException(status_code=404, detail="File not found.")
    headers = {"Content-Disposition": 'attachment; filename="my_song.mp3"'}
    return FileResponse(settings.file_path, media_type="audio/mpeg", headers=headers)
