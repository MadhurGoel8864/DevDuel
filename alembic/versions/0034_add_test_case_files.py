"""add test_case_files table (replaces Google Cloud Storage)

Revision ID: 0034
Revises: 0033
Create Date: 2026-12-29
"""

import sqlalchemy as sa
from alembic import op

revision = "0034"
down_revision = "0033"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "test_case_files",
        sa.Column("path", sa.String(512), primary_key=True),
        sa.Column("content", sa.Text(), nullable=False),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.func.now(),
            nullable=False,
        ),
    )
    # Hidden test cases must not be readable through Supabase's public API.
    # The backend connects as the table owner, which bypasses this.
    op.execute("ALTER TABLE test_case_files ENABLE ROW LEVEL SECURITY")


def downgrade() -> None:
    op.drop_table("test_case_files")
