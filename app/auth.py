# AD authentication

from fastapi import HTTPException
from ldap3 import Server, Connection, ALL, SIMPLE
from fastapi import Header, HTTPException, Depends

AD_DOMAIN = 'intlsos.com'  # NetBIOS domain

ADMIN_USERS = {
    "minghui.chew@internationalsos.com",
}

def is_admin(user: str) -> bool:
    return user in ADMIN_USERS

def authenticate_user(username: str, password: str) -> str:
    user_upn = username  # Expect UPN format e.g. user@intlsos.com
    server = Server(AD_DOMAIN, get_info=ALL)
    try:
        conn = Connection(
            server,
            user=user_upn,
            password=password,
            authentication=SIMPLE,
            auto_bind=True
        )
        print(f"Authenticated user: {user_upn}")
        return user_upn
    except Exception as e:
        print(f"Login failed for {user_upn}: {e}")
        raise HTTPException(status_code=401, detail="Invalid credentials")
    
async def get_current_user(x_user: str = Header(...)):
    if not x_user:
        raise HTTPException(status_code=401, detail="User header missing")
    return x_user