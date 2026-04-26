import sqlite3
import base64
import logging
from typing import Optional

logger = logging.getLogger(__name__)

class AuthVaultError(Exception):
    """Base exception for AuthVault operations."""
    pass

class AuthVault:
    """
    Local Credential Vault using SQLite.
    Stores and retrieves tokens securely using base64 encoding.
    """
    
    def __init__(self, db_path: str = "auth_vault.db", table_name: str = "credentials"):
        """
        Initialize the AuthVault with a SQLite database.
        
        Args:
            db_path (str): Path to the SQLite database file.
            table_name (str): Name of the table to store credentials.
        """
        self.db_path = db_path
        self.table_name = table_name
        self._init_db()

    def _get_connection(self) -> sqlite3.Connection:
        """Get a connection to the SQLite database."""
        try:
            conn = sqlite3.connect(self.db_path)
            conn.row_factory = sqlite3.Row
            return conn
        except sqlite3.Error as e:
            logger.error(f"Failed to connect to AuthVault database: {e}")
            raise AuthVaultError(f"Database connection failed: {e}") from e

    def _init_db(self) -> None:
        """Initialize the database table if it doesn't exist."""
        try:
            with self._get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute(f'''
                    CREATE TABLE IF NOT EXISTS {self.table_name} (
                        service TEXT PRIMARY KEY,
                        token TEXT NOT NULL,
                        updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                    )
                ''')
                conn.commit()
        except sqlite3.Error as e:
            logger.error(f"Failed to initialize AuthVault table: {e}")
            raise AuthVaultError(f"Database initialization failed: {e}") from e

    def _encode(self, data: str) -> str:
        """Encode string using base64."""
        return base64.b64encode(data.encode('utf-8')).decode('utf-8')

    def _decode(self, data: str) -> str:
        """Decode base64 string."""
        return base64.b64decode(data.encode('utf-8')).decode('utf-8')

    def save(self, service: str, token: str) -> bool:
        """
        Save a credential securely.
        
        Args:
            service (str): The name of the service or token identifier.
            token (str): The actual token or credential to save.
            
        Returns:
            bool: True if successful.
        """
        if not service or not token:
            raise AuthVaultError("Service and token cannot be empty")
            
        encoded_token = self._encode(token)
        try:
            with self._get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute(f'''
                    INSERT INTO {self.table_name} (service, token, updated_at)
                    VALUES (?, ?, CURRENT_TIMESTAMP)
                    ON CONFLICT(service) DO UPDATE SET 
                        token=excluded.token,
                        updated_at=CURRENT_TIMESTAMP
                ''', (service, encoded_token))
                conn.commit()
                return True
        except sqlite3.Error as e:
            logger.error(f"Failed to save credential for {service}: {e}")
            raise AuthVaultError(f"Failed to save credential: {e}") from e

    def retrieve(self, service: str) -> Optional[str]:
        """
        Retrieve a credential securely.
        
        Args:
            service (str): The name of the service or token identifier.
            
        Returns:
            Optional[str]: The decoded token if found, None otherwise.
        """
        if not service:
            raise AuthVaultError("Service cannot be empty")
            
        try:
            with self._get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute(f'SELECT token FROM {self.table_name} WHERE service = ?', (service,))
                row = cursor.fetchone()
                if row:
                    return self._decode(row['token'])
                return None
        except sqlite3.Error as e:
            logger.error(f"Failed to retrieve credential for {service}: {e}")
            raise AuthVaultError(f"Failed to retrieve credential: {e}") from e

    def delete(self, service: str) -> bool:
        """
        Delete a credential.
        
        Args:
            service (str): The name of the service or token identifier.
            
        Returns:
            bool: True if a credential was deleted, False otherwise.
        """
        if not service:
            raise AuthVaultError("Service cannot be empty")
            
        try:
            with self._get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute(f'DELETE FROM {self.table_name} WHERE service = ?', (service,))
                deleted = cursor.rowcount > 0
                conn.commit()
                return deleted
        except sqlite3.Error as e:
            logger.error(f"Failed to delete credential for {service}: {e}")
            raise AuthVaultError(f"Failed to delete credential: {e}") from e
