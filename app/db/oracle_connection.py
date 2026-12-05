import os
import oracledb
from dotenv import load_dotenv
# Load environment variables
load_dotenv()

# Oracle configuration
ORACLE_USER = os.getenv("ORACLE_USER")
ORACLE_PASSWORD = os.getenv("ORACLE_PASSWORD")
ORACLE_DSN = os.getenv("ORACLE_DSN")


# Validate configuration
if not ORACLE_USER:
    raise ValueError("ORACLE_USER is missing")

if not ORACLE_PASSWORD:
    raise ValueError("ORACLE_PASSWORD is missing")

if not ORACLE_DSN:
    raise ValueError("ORACLE_DSN is missing")


# Create Oracle connection
def get_oracle_connection():

    connection = oracledb.connect(
        user=ORACLE_USER,
        password=ORACLE_PASSWORD,
        dsn=ORACLE_DSN
    )

    return connection