# DB models

import os
from zoneinfo import ZoneInfo
from sqlalchemy import Column, Integer, String, DateTime, func
from sqlalchemy.orm import declarative_base
from datetime import datetime

Base = declarative_base()

class URL(Base):
    __tablename__ = "urls"
    __table_args__ = {'schema': 'public'}
    
    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    owner = Column(String, nullable=False)
    original_url = Column(String, nullable=False)
    short_code = Column(String, unique=False, index=True)

    @property
    def short_url(self):
        # base_url = os.environ.get("BASE_URL", "http://sin7vdevops001.intlsos.com")
        base_url = os.environ.get("BASE_URL", "http://link")
        # base_url = os.environ.get("BASE_URL", "http://10.2.2.50")
        return f"{base_url}/{self.short_code}"

    clicks = Column(Integer, default=0)
    created_at = datetime.now(ZoneInfo("Asia/Singapore")).replace(tzinfo=None)
    expires_at = Column(DateTime, nullable=True)