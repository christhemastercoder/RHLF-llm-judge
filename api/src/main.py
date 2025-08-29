from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import HTTPBasic, HTTPBasicCredentials
import uvicorn

from router import router
from repository import create_db_tables
from logging_config import set_stdout_stream_handler

import os
import secrets
from typing import Annotated
import logging
from contextlib import asynccontextmanager

log = logging.getLogger(__name__)
set_stdout_stream_handler(log)

security = HTTPBasic()
BASIC_AUTH_ENABLED = os.environ.get("BASIC_AUTH_ENABLED")
if BASIC_AUTH_ENABLED and BASIC_AUTH_ENABLED.lower() == "true":
    BASIC_AUTH_USERNAME = os.environ.get("BASIC_AUTH_USERNAME")
    BASIC_AUTH_PASSWORD = os.environ.get("BASIC_AUTH_PASSWORD")
    if not BASIC_AUTH_USERNAME or not BASIC_AUTH_PASSWORD:
        raise EnvironmentError(
            "Must set envrionment variables 'BASIC_AUTH_USERNAME' and 'BASIC_AUTH_PASSWORD' if 'BASIC_AUTH_ENABLED' set to 'true'"
        )


def get_current_username(
    credentials: Annotated[HTTPBasicCredentials, Depends(security)],
):
    current_username_bytes = credentials.username.encode("utf8")
    correct_username_bytes = BASIC_AUTH_USERNAME.encode("utf8")
    is_correct_username = secrets.compare_digest(
        current_username_bytes, correct_username_bytes
    )
    current_password_bytes = credentials.password.encode("utf8")
    correct_password_bytes = BASIC_AUTH_PASSWORD.encode("utf8")
    is_correct_password = secrets.compare_digest(
        current_password_bytes, correct_password_bytes
    )
    if not (is_correct_username and is_correct_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Basic"},
        )
    return credentials.username


if not BASIC_AUTH_ENABLED or BASIC_AUTH_ENABLED.lower() != "true":
    dependencies = []
else:
    dependencies = [Depends(get_current_username)]


@asynccontextmanager
async def lifespan(app: FastAPI):
    OVERWRITE_DB_ON_STARTUP = (
        os.environ.get("OVERWRITE_DB_ON_STARTUP", "false").lower() == "true"
    )
    log.warning(f"OVERWRITE_DB_ON_STARTUP={OVERWRITE_DB_ON_STARTUP}")
    # Create db tables
    create_db_tables(overwrite=OVERWRITE_DB_ON_STARTUP)
    yield
    # ... any cleanup steps below


app = FastAPI(dependencies=dependencies, lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    expose_headers=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(router)

if __name__ == "__main__":
    SERVER_PORT = os.environ.get("SERVER_PORT", None)
    if SERVER_PORT is None:
        log.warning("SERVER_PORT environment variable not set, defaulting to port 8000")
        SERVER_PORT = 8000
    else:
        SERVER_PORT = int(SERVER_PORT)
    uvicorn.run("main:app", host="0.0.0.0", port=SERVER_PORT, reload=True)
