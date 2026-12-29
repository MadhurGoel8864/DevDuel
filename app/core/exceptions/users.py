"""User domain exceptions."""

from typing import Optional

from app.core.exceptions.base import AppException


class UserNotFoundException(AppException):
    """
    Raised when a user is not found.

    HTTP Status: 404 Not Found
    Error Code: USER_NOT_FOUND

    Example:
        raise UserNotFoundException(user_id="123")
    """

    def __init__(self, user_id: Optional[str] = None, message: Optional[str] = None):
        details = {"user_id": user_id} if user_id else None
        super().__init__(
            code="USER_NOT_FOUND",
            message=(
                message or f"User with ID '{user_id}' not found"
                if user_id
                else "User not found"
            ),
            status_code=404,
            details=details,
        )


class UserAlreadyExistsException(AppException):
    """
    Raised when attempting to create a user that already exists.

    HTTP Status: 409 Conflict
    Error Code: USER_ALREADY_EXISTS

    Example:
        raise UserAlreadyExistsException(email="user@example.com")
    """

    def __init__(self, email: Optional[str] = None, message: Optional[str] = None):

        details = {"email": email} if email else None
        super().__init__(
            code="USER_ALREADY_EXISTS",
            message=(
                message or f"User with email '{email}' already exists"
                if email
                else "User already exists"
            ),
            status_code=409,
            details=details,
        )


class UserValidationException(AppException):
    """
    Raised when user data validation fails.

    HTTP Status: 400 Bad Request
    Error Code: USER_VALIDATION_ERROR

    Example:
        raise UserValidationException(
            message="Invalid email format",
            details={"field": "email", "value": "invalid"}
        )
    """

    def __init__(self, message: str, details: Optional[dict] = None):
        super().__init__(
            code="USER_VALIDATION_ERROR",
            message=message,
            status_code=400,
            details=details,
        )


class AlreadyOrganizerException(AppException):
    def __init__(self):
        super().__init__(
            code="ALREADY_ORGANIZER",
            message="You are already an organizer. Refresh the page to see the Organizer Panel.",
            status_code=409,
        )


class OrganizerRequestPendingException(AppException):
    def __init__(self):
        super().__init__(
            code="ORGANIZER_REQUEST_PENDING",
            message="You have already sent a request. You can send another one after 24 hours.",
            status_code=409,
        )


class NoAdminAvailableException(AppException):
    def __init__(self):
        super().__init__(
            code="NO_ADMIN_AVAILABLE",
            message="Organizer requests are not available right now. Please try again later.",
            status_code=503,
        )


class InvalidOrganizerRequestException(AppException):
    def __init__(self):
        super().__init__(
            code="INVALID_ORGANIZER_REQUEST",
            message="This approval link has expired or was already used.",
            status_code=400,
        )
