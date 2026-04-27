from fastapi import APIRouter, Depends, Header, HTTPException, Request
from fastapi.responses import RedirectResponse
from sqlalchemy.ext.asyncio import AsyncSession

from backend.shared.database import get_db
from backend.redirect_service.app.services.redirect_service import RedirectService


router = APIRouter(tags=["redirect"])


@router.get("/{short_code}")
async def redirect_short_url(
    short_code: str,
    request: Request,
    referer: str | None = Header(default=None),
    db: AsyncSession = Depends(get_db),
):
    payload = await RedirectService.resolve(short_code, db)
    if not payload:
        raise HTTPException(status_code=404, detail="Short URL not found")
    if payload["is_active"] != "true" or payload["is_flagged"] == "true":
        raise HTTPException(status_code=410, detail="Short URL inactive")
    if RedirectService.is_expired(payload.get("expires_at", "")):
        raise HTTPException(status_code=410, detail="Short URL expired")

    RedirectService.queue_click(
        short_code=short_code,
        payload=payload,
        user_agent=request.headers.get("user-agent"),
        referer=referer,
        client_ip=request.client.host if request.client else None,
    )
    return RedirectResponse(url=payload["target_url"], status_code=int(payload["redirect_type"]))
