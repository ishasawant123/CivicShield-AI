import mysql.connector
from config import Config


def get_db():
    """Open a new MySQL connection. Remember to close it after use."""
    return mysql.connector.connect(
        host=Config.DB_HOST,
        user=Config.DB_USER,
        password=Config.DB_PASSWORD,
        database=Config.DB_NAME,
    )