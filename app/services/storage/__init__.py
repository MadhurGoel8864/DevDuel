# app/services/storage/__init__.py
"""
Test case storage module.

Provides a singleton service that keeps test case files in Postgres.
"""

from app.services.storage.database import DatabaseStorageService, StorageError

storage_service = DatabaseStorageService()

__all__ = ["StorageError", "storage_service"]
