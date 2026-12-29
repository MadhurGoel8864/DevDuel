# app/services/storage/database.py
"""
Postgres-backed storage for problem test case files.

Each problem's test cases are stored as one JSON document in
``test_case_files``, keyed by path:

    problems/<problem_slug>/testcases.json
    custom_problems/<custom_problem_id>/testcases.json

Each document is a list of test case objects:
    [
        {"input": "...", "expected_output": "...", "is_sample": true},
        {"input": "...", "expected_output": "...", "is_sample": false}
    ]

Methods are synchronous because callers run them in a thread executor.
"""

import json
import logging
from typing import Any

from sqlalchemy import Engine, create_engine, delete, func, select
from sqlalchemy.dialects.postgresql import insert

from app.core.config import settings
from app.database.models.test_case_files import TestCaseFile

logger = logging.getLogger(__name__)

_URL_PREFIX = "db://"
# URLs saved while test cases lived in Google Cloud Storage. Their object path
# matches ours, so existing problems keep working without rewriting the URL.
_LEGACY_URL_PREFIX = "gs://"


class StorageError(Exception):
    """Raised when a storage operation fails."""


def _path_from_url(url: str) -> str:
    """Return the storage path from a db:// or legacy gs://bucket/ URL."""
    if url.startswith(_URL_PREFIX):
        path = url[len(_URL_PREFIX) :]
    elif url.startswith(_LEGACY_URL_PREFIX):
        path = url[len(_LEGACY_URL_PREFIX) :].partition("/")[2]
    else:
        path = ""
    if not path:
        raise StorageError(f"Invalid test cases URL: {url}")
    return path


class DatabaseStorageService:
    """Stores and loads test case files in Postgres."""

    def __init__(self) -> None:
        self._engine: Engine | None = None

    def _get_engine(self) -> Engine:
        """Create the engine on first use, so processes that never touch test
        cases (the ARQ worker) open no extra connections."""
        if self._engine is None:
            if not settings.SQLALCHEMY_DATABASE_URL:
                raise StorageError("SQLALCHEMY_DATABASE_URL is not configured.")
            self._engine = create_engine(
                settings.SQLALCHEMY_DATABASE_URL,
                pool_size=1,
                max_overflow=2,
                pool_pre_ping=True,
            )
        return self._engine

    def save(self, path: str, test_cases: list[dict[str, Any]]) -> str:
        """Create or replace the file at ``path`` and return its URL."""
        content = json.dumps(test_cases, ensure_ascii=False)
        stmt = insert(TestCaseFile).values(path=path, content=content)
        stmt = stmt.on_conflict_do_update(
            index_elements=[TestCaseFile.path],
            set_={"content": stmt.excluded.content, "updated_at": func.now()},
        )
        try:
            with self._get_engine().begin() as conn:
                conn.execute(stmt)
        except StorageError:
            raise
        except Exception as e:
            logger.error(f"Failed to save test cases at '{path}': {e}")
            raise StorageError(f"Failed to save test cases at '{path}'") from e

        logger.info(f"Saved {len(test_cases)} test cases at '{path}'")
        return f"{_URL_PREFIX}{path}"

    def upload_test_cases(
        self, problem_slug: str, test_cases: list[dict[str, Any]]
    ) -> str:
        """Store a built-in problem's test cases and return their URL."""
        return self.save(f"problems/{problem_slug}/testcases.json", test_cases)

    def upload_custom_test_cases(
        self, custom_problem_id: str, test_cases: list[dict[str, Any]]
    ) -> str:
        """Store a custom problem's test cases and return their URL.

        Keyed by ID rather than slug so that renaming a custom problem
        (which regenerates the slug) does not orphan its test cases.
        """
        return self.save(
            f"custom_problems/{custom_problem_id}/testcases.json", test_cases
        )

    def download_test_cases_from_url(self, url: str) -> list[dict[str, Any]]:
        """Load test cases by the URL saved on the problem.

        Raises:
            StorageError: If the URL is invalid, or the file is missing or
                unreadable.
        """
        path = _path_from_url(url)
        try:
            with self._get_engine().connect() as conn:
                content = conn.scalar(
                    select(TestCaseFile.content).where(TestCaseFile.path == path)
                )
            if content is None:
                raise StorageError(f"No test cases stored at '{path}'")
            test_cases = json.loads(content)
        except StorageError:
            raise
        except Exception as e:
            logger.error(f"Failed to load test cases from '{path}': {e}")
            raise StorageError(f"Failed to load test cases from '{path}'") from e

        logger.info(f"Loaded {len(test_cases)} test cases from '{path}'")
        return test_cases

    def delete_test_cases(self, problem_slug: str) -> None:
        """Delete a built-in problem's test cases, if stored."""
        path = f"problems/{problem_slug}/testcases.json"
        try:
            with self._get_engine().begin() as conn:
                conn.execute(delete(TestCaseFile).where(TestCaseFile.path == path))
        except StorageError:
            raise
        except Exception as e:
            logger.error(f"Failed to delete test cases at '{path}': {e}")
            raise StorageError(f"Failed to delete test cases at '{path}'") from e
