from fastapi import APIRouter, Depends, HTTPException, Request
from sqlalchemy.ext.asyncio import AsyncSession

from backend.shared.database import get_db
from backend.shared.models import User
from backend.shared.redis_client import redis_client
from backend.url_service.app.dependencies.auth import get_current_user
from backend.url_service.app.schemas.url import URLCreate, URLResponse, URLUpdate
from backend.url_service.app.services.url_service import URLService


router = APIRouter(prefix="/api/v1/urls", tags=["urls"])


async def enforce_rate_limit(request: Request) -> None:
    client_ip = request.client.host if request.client else "unknown"
    key = f"rate-limit:create:{client_ip}"
    count = await redis_client.incr(key)
    if count == 1:
        await redis_client.expire(key, 60)
    if count > 30:
        raise HTTPException(status_code=429, detail="Rate limit exceeded")


@router.post("", response_model=URLResponse, dependencies=[Depends(enforce_rate_limit)])
async def create_url(
    payload: URLCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> URLResponse:
    try:
        url = await URLService.create_url(
            db=db,
            user_id=current_user.id,
            original_url=str(payload.original_url),
            custom_alias=payload.custom_alias,
            expires_at=payload.expires_at,
            redirect_type=payload.redirect_type,
            title=payload.title,
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    return URLResponse(**URLService.to_response(url))


@router.get("", response_model=list[URLResponse])
async def list_urls(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> list[URLResponse]:
    urls = await URLService.list_urls(db, current_user.id)
    return [URLResponse(**URLService.to_response(url)) for url in urls]


@router.patch("/{url_id}", response_model=URLResponse)
async def update_url(
    url_id: int,
    payload: URLUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> URLResponse:
    url = await URLService.get_url(db, url_id, current_user.id)
    if not url:
        raise HTTPException(status_code=404, detail="URL not found")
    updated = await URLService.update_url(db, url, payload.model_dump(exclude_unset=True))
    return URLResponse(**URLService.to_response(updated))
