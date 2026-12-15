import os
import oracledb

from dotenv import load_dotenv
from app.core.logger import logger

load_dotenv(override=True)

ORACLE_USER = os.getenv("ORACLE_USER")
ORACLE_PASSWORD = os.getenv("ORACLE_PASSWORD")
ORACLE_DSN = os.getenv("ORACLE_DSN")

if not ORACLE_USER or not ORACLE_PASSWORD or not ORACLE_DSN:
    raise ValueError("Oracle database configuration is missing")


# Create Oracle connection pool
pool = oracledb.create_pool(
    user=ORACLE_USER,
    password=ORACLE_PASSWORD,
    dsn=ORACLE_DSN,
    min=2,
    max=10,
    increment=1,
    getmode=oracledb.POOL_GETMODE_WAIT,
    wait_timeout=10000
)

logger.info("Oracle connection pool initialized")


def get_oracle_connection():
    try:
        connection = pool.acquire()

        logger.info("Oracle database connection acquired")

        return connection

    except Exception:
        logger.exception("Failed to acquire Oracle database connection")
        raise


def close_oracle_pool():
    pool.close()
    logger.info("Oracle connection pool closed")