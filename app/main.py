# FastAPI app entrypoint

from zoneinfo import ZoneInfo
from datetime import datetime
from fastapi.middleware.cors import CORSMiddleware
from fastapi import FastAPI, Depends, HTTPException, Request, status, Header
from fastapi.responses import Response
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from . import models, schemas, crud, database, auth
from contextlib import asynccontextmanager
import traceback
from starlette.responses import RedirectResponse as StarletteRedirect
from pydantic import BaseModel
import logging
import sys

class LoginRequest(BaseModel):
    username: str
    password: str

logging.basicConfig(
    filename="ihurls_backend.log",
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s"
)

def handle_exception(exc_type, exc_value, exc_traceback):
    if issubclass(exc_type, KeyboardInterrupt):
        sys.__excepthook__(exc_type, exc_value, exc_traceback)
        return
    logging.error("Uncaught exception", exc_info=(exc_type, exc_value, exc_traceback))

sys.excepthook = handle_exception

@asynccontextmanager
async def lifespan(app: FastAPI):
    logging.info("Lifespan starting... Initializing DB...")
    async with database.engine.begin() as conn:
        await conn.run_sync(models.Base.metadata.create_all)
    logging.info("Tables should now be created (if they didn't already exist).")
    yield
    logging.info("Lifespan ending... Cleaning up...")
app = FastAPI(lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://10.2.2.50",
        "http://10.2.2.50:8000",
        "http://10.2.2.50/ihurls",
        "https://10.2.2.50/ihurls",
        'http://sin7vdevops001.intlsos.com',
        'https://sin7vdevops001.intlsos.com',
        'http://sin7vdevops001.intlsos.com/ihurls/',
        'https://sin7vdevops001.intlsos.com/ihurls/',
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.middleware("http")
async def log_requests(request: Request, call_next):
    logging.info(f"Request Headers: {dict(request.headers)}")
    logging.info(f"Incoming request: {request.method} {request.url}")
    response = await call_next(request)
    return response

@app.post("/shorten", response_model=schemas.URLInfo)
async def create_url(url: schemas.URLCreate, db: AsyncSession = Depends(database.get_db)):
    try:
        logging.info(f"📥 Payload: {url}")
        result = await crud.create_short_url(db, url)
        logging.info(f"✅ Created URL: {result}")
        return result
    except ValueError as ve:
        logging.error("❌ ValueError in /shorten:", ve)
        raise HTTPException(status_code=400, detail=str(ve))
    except Exception as e:
        logging.error(f"[❌ Unhandled Exception in /shorten] {e}")
        import traceback
        logging.error(traceback.format_exc())
        raise HTTPException(status_code=500, detail="❌ Internal Server Error in /shorten")

@app.post("/login")
async def login_ad(credentials: LoginRequest):
    try:
        user = auth.authenticate_user(credentials.username, credentials.password)
        return {"message": "Login successful", "user": user}
    except HTTPException as e:
        raise e
    except Exception as e:
        logging.info(f"Unexpected login error: {e}")
        import traceback
        logging.error(traceback.format_exc())
        raise HTTPException(status_code=500, detail="Internal server error during login")

@app.get("/me")
async def get_current_user_info(current_user: str = Depends(auth.get_current_user)):
    return {
        "username": current_user,
        "is_admin": auth.is_admin(current_user)
    }

@app.get("/urls", response_model=list[schemas.URLInfo])
async def list_urls(
    db: AsyncSession = Depends(database.get_db),
    current_user: str = Depends(auth.get_current_user)
):
    try:
        if auth.is_admin(current_user):
            result = await db.execute(select(models.URL))
        else:
            result = await db.execute(select(models.URL).where(models.URL.owner == current_user))
        urls = result.scalars().all()
        return [
            schemas.URLInfo(
                id=url.id,
                owner=url.owner,
                original_url=url.original_url,
                short_code=url.short_code,
                short_url=url.short_url,
                clicks=url.clicks,
                created_at=url.created_at,
                expires_at=url.expires_at
            )
            for url in urls
        ]
    except Exception as e:
        logging.info("Error in /urls:", e)
        import traceback
        logging.error(traceback.format_exc())
        raise HTTPException(status_code=500, detail="Internal server error in /urls")

@app.api_route("/{short_code}", methods=["GET", "HEAD"], include_in_schema=False)
async def redirect(short_code: str, db: AsyncSession = Depends(database.get_db)):
    try:
        url = await crud.get_url_by_code(db, short_code)
        if url is None:
            raise HTTPException(status_code=404, detail="URL not found")

        if url.expires_at and datetime.now().replace(tzinfo=None) > url.expires_at:
            raise HTTPException(status_code=410, detail="This URL has expired.")

        url.clicks += 1
        await db.commit()

        return StarletteRedirect(url.original_url, status_code=302)
    except Exception as e:
        logging.error(f"Redirect error: {e}")
        raise HTTPException(status_code=500, detail=f"Internal server error during redirect: {str(e)}")
    
@app.delete("/urls/{short_code}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_url(short_code: str, db: AsyncSession = Depends(database.get_db), x_user: str = Header(...)):
    admin = auth.is_admin(x_user)
    success = await crud.delete_url_owner_or_admin(db, short_code, x_user, is_admin=admin)
    if not success:
        raise HTTPException(status_code=404, detail="URL not found or not owned by you")