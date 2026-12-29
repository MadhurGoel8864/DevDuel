"""Organizer access requests.

A user asks for organizer access, every platform admin gets an email with an
approval link, and opening that link makes the user an organizer. Requests live
only in Redis, like password reset tokens.
"""

import logging
import secrets

from fastapi import Depends
from redis.asyncio import Redis

from app.api.users.dao.users import UserDAO, get_user_dao
from app.core.exceptions import UserNotFoundException
from app.core.exceptions.users import (
    AlreadyOrganizerException,
    InvalidOrganizerRequestException,
    NoAdminAvailableException,
    OrganizerRequestPendingException,
)
from app.core.redis import get_redis_client
from app.database.models.users import User

logger = logging.getLogger(__name__)

APPROVAL_LINK_SECONDS = 7 * 24 * 3600
# How long a user must wait before asking again.
PENDING_SECONDS = 24 * 3600


def _token_key(token: str) -> str:
    return f"organizer_request:{token}"


def _pending_key(user_id: str) -> str:
    return f"organizer_request_pending:{user_id}"


class OrganizerRequestService:
    def __init__(self, user_dao: UserDAO, redis: Redis):
        self._user_dao = user_dao
        self._redis = redis

    async def is_pending(self, user_id: str) -> bool:
        return bool(await self._redis.exists(_pending_key(user_id)))

    async def create(self, user_id: str) -> tuple[User, list[str], str]:
        """Return (requester, admin emails, approval token).

        The caller emails the admins, then calls mark_pending. That order means
        a failed email does not stop the user from trying again.
        """
        user = await self._user_dao.get_by_id(user_id)
        if not user:
            raise UserNotFoundException(user_id=user_id)
        if user.is_organizer:
            raise AlreadyOrganizerException()
        if await self.is_pending(user_id):
            raise OrganizerRequestPendingException()

        admin_emails = await self._user_dao.get_admin_emails()
        if not admin_emails:
            logger.error("Organizer request failed: no active admin user exists")
            raise NoAdminAvailableException()

        token = secrets.token_urlsafe(32)
        await self._redis.setex(_token_key(token), APPROVAL_LINK_SECONDS, user_id)
        return user, admin_emails, token

    async def mark_pending(self, user_id: str) -> None:
        await self._redis.setex(_pending_key(user_id), PENDING_SECONDS, "1")

    async def approve(self, token: str) -> User:
        """Make the requester an organizer. Each link works once."""
        user_id = await self._redis.get(_token_key(token))
        if not user_id:
            raise InvalidOrganizerRequestException()

        user = await self._user_dao.make_organizer(user_id)
        if not user:
            raise UserNotFoundException(user_id=user_id)
        await self._redis.delete(_token_key(token), _pending_key(user_id))
        logger.info(f"Organizer access approved for user {user_id}")
        return user


async def get_organizer_request_service(
    user_dao: UserDAO = Depends(get_user_dao),
    redis: Redis = Depends(get_redis_client),
) -> OrganizerRequestService:
    return OrganizerRequestService(user_dao, redis)
