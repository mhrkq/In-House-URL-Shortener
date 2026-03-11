# DB access functions

from zoneinfo import ZoneInfo
from datetime import datetime, timedelta
import os
import random
import string
from sqlalchemy import and_
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy.exc import IntegrityError
from . import models, schemas
from typing import Optional
from fastapi import HTTPException
import traceback
import logging

logging.basicConfig(
    filename="ihurls_backend.log",
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s"
)

def calculate_expiry(duration: str) -> Optional[datetime]:
    now = datetime.now(ZoneInfo("Asia/Singapore"))
    mapping = {
        "10m": timedelta(minutes=10),
        "1h": timedelta(hours=1),
        "1d": timedelta(days=1),
        "7d": timedelta(days=7),
        "1mo": timedelta(days=30),
    }
    if duration in mapping:
        expires = now + mapping[duration]
        return expires.replace(tzinfo=None) # convert to naive datetime (drop tz info) for DB storage
    else:
        return None

async def create_short_url(db: AsyncSession, url: schemas.URLCreate):
    short_code = url.custom_alias or ''.join(random.choices(string.ascii_letters + string.digits, k=6))
    expires_at = calculate_expiry(url.expiry_duration)
    db_url = models.URL(
        owner=url.owner,
        original_url=str(url.original_url),
        short_code=short_code,
        clicks=0,
        expires_at=expires_at
    )
    db.add(db_url)
    try:
        await db.commit()
        await db.refresh(db_url)
        return db_url
    except IntegrityError as e:
        await db.rollback()
        logging.error("IntegrityError: Short code already exists")
        logging.error(traceback.format_exc())
        raise ValueError("Short code already exists")
    except Exception as e:
        await db.rollback()
        logging.error("Unhandled Exception in create_short_url")
        logging.error("Exception: %s", repr(e))
        logging.error("Traceback:\n%s", traceback.format_exc())  # full trace
        raise HTTPException(status_code=500, detail="Unexpected error during URL creation")

async def get_url_by_code(db: AsyncSession, code: str):
    result = await db.execute(
        select(models.URL).where(models.URL.short_code == code).limit(1)
    )
    return result.scalar_one_or_none()

async def get_all_urls(db: AsyncSession, limit: int = 100):
    try:
        result = await db.execute(
            select(models.URL).order_by(models.URL.created_at.desc()).limit(limit)
        )
        urls = result.scalars().all()
        logging.info(f"Retrieved {len(urls)} URLs")

        BASE_URL = os.environ.get("BASE_URL", "http://10.2.2.50:8000")

        return [
            schemas.URLInfo(
                id=url.id,
                owner=url.owner,
                original_url=url.original_url,
                short_code=url.short_code,
                short_url=f"{BASE_URL}/{url.short_code}",
                clicks=url.clicks,
                created_at=url.created_at,
                expires_at=url.expires_at
            )
            for url in urls
        ]
    except Exception as e:
        logging.error(f"Error in get_all_urls: {e}")
        raise

async def delete_url_owner_or_admin(db: AsyncSession, code: str, owner: str, is_admin: bool = False):
    if is_admin:
        result = await db.execute(
            select(models.URL).where(models.URL.short_code == code)
        )
    else:
        result = await db.execute(
            select(models.URL).where(
                and_(models.URL.short_code == code, models.URL.owner == owner)
            )
        )
    url = result.scalar_one_or_none()
    if url:
        await db.delete(url)
        await db.commit()
        return True
    return False