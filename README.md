# **In-House URL Shortener**

A FastAPI-based URL shortener backend with authentication, role-based access control, and click tracking.
It supports URL creation, redirection, listing, deletion, and optional expiration.

---

## Architecture Overview

The backend is built using:

* **FastAPI** — API framework
* **SQLAlchemy (Async)** — database ORM
* **Pydantic** — request and response validation
* **CORS Middleware** — cross-origin access
* **Logging** — request and error tracking
* **Authentication module** — user authentication and authorisation

Main modules used:

```
models.py     -> SQLAlchemy models
schemas.py    -> Pydantic schemas
crud.py       -> database operations
database.py   -> async DB engine/session
auth.py       -> authentication & authorisation
main.py       -> FastAPI entrypoint
```

---

## Application Lifecycle

The application uses a **FastAPI lifespan context** to initialise the database.

```python
@asynccontextmanager
async def lifespan(app: FastAPI):
    async with database.engine.begin() as conn:
        await conn.run_sync(models.Base.metadata.create_all)
    yield
```

When the application starts:

* Database tables are automatically created (if missing).
* Logs are written to `ihurls_backend.log`.

---

## Logging

Logging is configured to record:

* Application startup
* Incoming requests
* Payload data
* Errors and stack traces

Example configuration:

```python
logging.basicConfig(
    filename="ihurls_backend.log",
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s"
)
```

Uncaught exceptions are also captured using a custom `sys.excepthook`.

---

## CORS Configuration

The API allows cross-origin requests from configured frontend origins.

Example:

```
http://10.2.2.50
http://10.2.2.50:8000
http://10.2.2.50/ihurls
https://10.2.2.50/ihurls
```

Replace placeholders with your production domain:

```
http://<YOUR_WEBSITE>
https://<YOUR_WEBSITE>
```

---

## Request Logging Middleware

Every incoming request is logged for debugging and auditing.

```python
@app.middleware("http")
async def log_requests(request: Request, call_next):
```

Logged data includes:

* HTTP method
* Request URL
* Request headers

---

## Authentication

Authentication is handled by the `auth` module.

Features:

* User login
* Current user validation
* Admin role detection

Admin users have elevated privileges such as viewing all URLs.

---

## API Endpoints

---

### 1. Login

Authenticate a user.

```
POST /login
```

#### Request

```json
{
  "username": "user",
  "password": "password"
}
```

#### Response

```json
{
  "message": "Login successful",
  "user": "username"
}
```

---

### 2. Get Current User

Returns information about the authenticated user.

```
GET /me
```

#### Response

```json
{
  "username": "john",
  "is_admin": true
}
```

---

### 3. Create Short URL

Creates a shortened URL.

```
POST /shorten
```

#### Request

```json
{
  "original_url": "https://example.com",
  "expires_at": "2026-12-31T00:00:00"
}
```

#### Response

```json
{
  "id": 1,
  "owner": "john",
  "original_url": "https://example.com",
  "short_code": "abc123",
  "short_url": "https://domain/abc123",
  "clicks": 0,
  "created_at": "2026-03-10T12:00:00",
  "expires_at": "2026-12-31T00:00:00"
}
```

---

### 4. List URLs

Retrieve URLs created by the current user.

```
GET /urls
```

#### Behavior

* **Admin users** see all URLs.
* **Regular users** only see their own URLs.

#### Response

```json
[
  {
    "id": 1,
    "owner": "john",
    "original_url": "https://example.com",
    "short_code": "abc123",
    "short_url": "https://domain/abc123",
    "clicks": 5
  }
]
```

---

### 5. Redirect Short URL

Redirects a short code to its original URL.

```
GET /{short_code}
HEAD /{short_code}
```

Example:

```
GET /abc123
```

#### Behavior

* Finds the original URL
* Increments click counter
* Returns a **302 redirect**

#### Possible Errors

| Status | Description    |
| ------ | -------------- |
| 404    | URL not found  |
| 410    | URL expired    |
| 500    | Internal error |

---

### 6. Delete URL

Deletes a shortened URL.

```
DELETE /urls/{short_code}
```

#### Headers

```
X-User: username
```

#### Behavior

* Admin can delete any URL
* Regular users can delete only their own URLs

#### Response

```
204 No Content
```

---

## URL Expiration

If a URL has an `expires_at` value and the current time exceeds it:

```
410 Gone
```

Response:

```
This URL has expired
```

---

## Error Handling

The API provides structured error handling for:

* Invalid input
* Authentication failures
* Database issues
* Unexpected exceptions

Errors are logged with full stack traces.

---

## Running the Server

Start the application with:

```bash
uvicorn app.main:app --reload
```

Example production command:

```bash
uvicorn app.main:app --host 0.0.0.0 --port 8000
```

---

## Features Summary

- URL shortening
- Click tracking
- Expiration support
- Authentication
- Admin privileges
- Async database support
- Structured logging
- CORS support

---

## Installation (for development)

1. Clone the repository.

2. (Optional but recommended) Create a virtual environment.
   ```
   python -m venv ihurls-env
   ```

3. Activate the virtual environment.
   ```
   ihurls-env\Scripts\activate
   ```

4. Ensure that `pip` is upgraded.
   ```
   python -m pip install --upgrade pip
   ```

5. Install packages.
   ```
   pip install -r requirements.txt
   ```
   OR
   ```
   pip install annotated-types
   pip install anyio
   pip install asyncpg
   pip install certifi
   pip install click
   pip install colorama
   pip install dnspython
   pip install email_validator
   pip install fastapi
   pip install fastapi-cli
   pip install greenlet
   pip install h11
   pip install httpcore
   pip install httptools
   pip install httpx
   pip install idna
   pip install itsdangerous
   pip install Jinja2
   pip install ldap3
   pip install markdown-it-py
   pip install MarkupSafe
   pip install mdurl
   pip install orjson
   pip install psycopg2-binary
   pip install pyasn1
   pip install pydantic
   pip install pydantic-extra-types
   pip install pydantic-settings
   pip install pydantic_core
   pip install Pygments
   pip install python-dotenv
   pip install python-multipart
   pip install PyYAML
   pip install redis
   pip install rich
   pip install rich-toolkit
   pip install shellingham
   pip install sniffio
   pip install SQLAlchemy
   pip install starlette
   pip install typer
   pip install typing-inspection
   pip install typing_extensions
   pip install tzdata
   pip install ujson
   pip install uvicorn
   pip install watchfiles
   pip install websockets
   ```

6. Move the `web.config` file out of the root folder such that it is in the same directory as the root folder.

7. Frontend - React, Backend - FastAPI, Database - PostgreSQL. 

8. The frontend is hosted under Default Web Site in Internet Information Services (IIS) as an application (ihurls). 

9. The backend is run as a service using Non-Sucking Service Manager (NSSM).

10. Download PostgreSQL at https://www.postgresql.org/download/ and optionally pgAdmin.

11. Create User and Database. You do not have to follow the names and password used.
   ```
   CREATE USER url_shortener_user WITH PASSWORD '1234';
   ```
   ```
   CREATE DATABASE url_shortener OWNER url_shortener_user;
   ```

12. Grant privileges.
   ```
   GRANT ALL PRIVILEGES ON DATABASE url_shortener TO url_shortener_user;
   ```

13. Connect to the Database, if you are not using pgAdmin.
   ```
   psql -U url_shortener_user -d url_shortener -h localhost
   ```

14. Create the “urls” Table.
   ```
   CREATE TABLE urls (
       id SERIAL PRIMARY KEY,
       owner TEXT NOT NULL,
       original_url TEXT NOT NULL,
       short_code TEXT UNIQUE NOT NULL,
       clicks INTEGER DEFAULT 0,
       created_at TIMESTAMP DEFAULT NOW(),
       expires_at TIMESTAMP
   );
   ```
   To view the "urls" table, run:
   ```
   SELECT * FROM urls
   ```

15. Download NSSM at https://nssm.cc/download .

16. Run Command Prompt as administrator. Use NSSM to install the backend as a service.
   ```
   nssm install <servicename>
   ``` 

17. Edit service in NSSM service editor.
   ```
   Application Path: path to python application (should be in ihurls-env)
   Startup Directory: path to root folder
   Arguments: -m uvicorn app.main:app --host 0.0.0.0 --port 8000
   ```
   To check that the service is running, run:
   ```
   nssm status <servicename>
   ```
   Ensure that it returns `SERVICE_RUNNING`. If not, run: 
   ```
   nssm restart <servicename>
   ```
   Ensure that it returns 
   ```
   <servicename>: STOP: The operation completed successfully.
   <servicename>: START: The operation completed successfully.
   ```

## Maintenance

When encountering backend error:

Go to the source code and uncomment all lines that contain `logging` in `main.py` and crud.py. 

Recreate the error and refer to `ihurls_backend.log` for error logs.

<br />

To Edit Admins of the URL Shortener:

Go to the source code, `auth.py`. 

Find `ADMIN_USERS`.

Any email in this set will become an admin, with the ability to read, use and delete the short URLs of every user. 

After updating the `ADMIN_USERS` set, run Command Prompt as administrator on the server the backend is hosted on, and run:
   ```
   nssm restart <servicename>
   ```
Ensure that it returns
   ```
   <servicename>: STOP: The operation completed successfully.
   <servicename>: START: The operation completed successfully.
   ```

<br />

After making edits on the frontend:

Ensure that you are running your IDE (e.g. visual studio code) as administrator.

Ensure that you are in the frontend folder (e.g. ihURLs\frontend).

To apply the edits, run:
   ```
   npm run build
   ``` 