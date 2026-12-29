"""Email templates for organizer access requests."""

from html import escape


def _page(title: str, body: str, button_label: str, url: str, note: str) -> str:
    return f"""
    <!DOCTYPE html>
    <html>
    <head><meta charset="UTF-8"></head>
    <body style="font-family:-apple-system,BlinkMacSystemFont,'Segoe UI',Roboto,Arial,sans-serif;
                 line-height:1.6; color:#333; max-width:600px; margin:0 auto; padding:20px;">
        <div style="background:#f9f9f9; border-radius:8px; padding:30px; border:1px solid #e0e0e0;">
            <h1 style="text-align:center; font-size:24px; color:#2c3e50; margin:0 0 24px;">{title}</h1>
            {body}
            <div style="text-align:center; margin:30px 0;">
                <a href="{escape(url)}" style="display:inline-block; background:#2563eb; color:#ffffff;
                   text-decoration:none; padding:14px 32px; border-radius:6px; font-size:16px;
                   font-weight:bold;">{button_label}</a>
            </div>
            <p style="font-size:13px; color:#555;">{note}</p>
            <p style="text-align:center; margin-top:30px; font-size:12px; color:#7f8c8d;">
                This is an automated message from DevDuel, please do not reply.
            </p>
        </div>
    </body>
    </html>
    """


def organizer_request_template(
    requester_name: str, requester_email: str, approve_url: str
) -> tuple[str, str]:
    """Email sent to an admin. Requester details are user input, so they are escaped."""
    body = (
        f"<p><strong>{escape(requester_name)}</strong> ({escape(requester_email)}) "
        "wants to become an organizer on DevDuel.</p>"
        "<p>Organizers can create contests, add problems and run auctions.</p>"
    )
    return f"Organizer request from {requester_email}", _page(
        "Organizer Access Request",
        body,
        "Make them an organizer",
        approve_url,
        "Clicking the button approves the request straight away. The link works once and "
        "expires in 7 days. To decline, ignore this email. Don't forward it: anyone with "
        "the link can approve the request.",
    )


def organizer_approved_template(name: str, organizer_url: str) -> tuple[str, str]:
    """Email sent to the requester once approved."""
    body = (
        f"<p>Hello {escape(name)},</p>"
        "<p>Your request was approved. You can now create and manage contests on DevDuel.</p>"
    )
    return "You're now a DevDuel organizer", _page(
        "You're an Organizer",
        body,
        "Open the Organizer Panel",
        organizer_url,
        "If DevDuel is already open, refresh the page to see the Organizer Panel.",
    )
