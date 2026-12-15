import os
import secrets

from dotenv import load_dotenv
from fastapi import HTTPException, Security
from fastapi.security import APIKeyHeader

from app.core.logger import logger

load_dotenv(override=True)

API_SECRET_KEY = os.getenv("API_SECRET_KEY")

api_key_header = APIKeyHeader(
    name="X-API-Key",
    auto_error=False
)


async def verify_api_key(api_key: str = Security(api_key_header)):

    if not API_SECRET_KEY:
        logger.error("API_SECRET_KEY is not configured")
        raise HTTPException(
            status_code=500,
            detail="API security configuration error"
        )

    if not api_key or not secrets.compare_digest(
        api_key,
        API_SECRET_KEY
    ):
        logger.warning("Unauthorized API access attempt")

        raise HTTPException(
            status_code=401,
            detail="Invalid or missing API key"
        )

    return True