# DB connection

from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker

# DATABASE_URL = "postgresql+asyncpg://username:password@localhost/url_shortener"
DATABASE_URL = "postgresql+asyncpg://url_shortener_user:1234@localhost/url_shortener"

engine = create_async_engine(DATABASE_URL, echo=True)
AsyncSessionLocal = sessionmaker(bind=engine, class_=AsyncSession, expire_on_commit=False)

async def get_db():
    async with AsyncSessionLocal() as session:
        yield session