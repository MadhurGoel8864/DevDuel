"""Organizer Request Handlers"""

from arq.connections import ArqRedis
from fastapi import Body, Depends

from app.api.auth.dependencies import get_current_user
from app.api.auth.schemas.auth import UserWithPermissions
from app.api.users.schemas.users import (
    OrganizerApprovalRequest,
    OrganizerApprovalResponse,
    OrganizerApprovalResponseData,
    OrganizerRequestStatusData,
    OrganizerRequestStatusResponse,
)
from app.api.users.services.organizer_requests import (
    OrganizerRequestService,
    get_organizer_request_service,
)
from app.core.arq_pool import get_arq_pool_dep
from app.core.config import settings


async def get_organizer_request_handler(
    current_user: UserWithPermissions = Depends(get_current_user),
    service: OrganizerRequestService = Depends(get_organizer_request_service),
) -> OrganizerRequestStatusResponse:
    """Tell whether the current user has a recent organizer request."""
    pending = await service.is_pending(current_user.user_id)
    return OrganizerRequestStatusResponse(data=OrganizerRequestStatusData(pending=pending))


async def create_organizer_request_handler(
    current_user: UserWithPermissions = Depends(get_current_user),
    service: OrganizerRequestService = Depends(get_organizer_request_service),
    arq_pool: ArqRedis = Depends(get_arq_pool_dep),
) -> OrganizerRequestStatusResponse:
    """Email the platform admins a link that approves the current user."""
    user, admin_emails, token = await service.create(current_user.user_id)
    for admin_email in admin_emails:
        await arq_pool.enqueue_job(
            "send_organizer_request_task",
            admin_email=admin_email,
            requester_name=user.full_name or user.username,
            requester_email=user.email,
            approve_url=f"{settings.FRONTEND_ORGANIZER_APPROVE_URL}?token={token}",
        )
    await service.mark_pending(user.id)
    return OrganizerRequestStatusResponse(data=OrganizerRequestStatusData(pending=True))


async def approve_organizer_request_handler(
    request: OrganizerApprovalRequest = Body(...),
    service: OrganizerRequestService = Depends(get_organizer_request_service),
    arq_pool: ArqRedis = Depends(get_arq_pool_dep),
) -> OrganizerApprovalResponse:
    """Approve a request. The emailed token is the authorization, so no login is needed."""
    user = await service.approve(request.data.token)
    await arq_pool.enqueue_job(
        "send_organizer_approved_task",
        email=user.email,
        name=user.full_name or user.username,
        organizer_url=f"{settings.FRONTEND_BASE_URL}/admin",
    )
    return OrganizerApprovalResponse(
        data=OrganizerApprovalResponseData(
            name=user.full_name or user.username, email=user.email
        )
    )
