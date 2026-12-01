"""seed system roles

Revision ID: 071c1fe64dc8
Revises: 771c863139aa
Create Date: 2026-09-13 22:51:22.808683

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '071c1fe64dc8'
down_revision: Union[str, Sequence[str], None] = '771c863139aa'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    op.execute(
        sa.text(
            """
            INSERT INTO roles (name)
            VALUES ('owner'), ('manager'), ('employee')
            ON CONFLICT (name) DO NOTHING
            """
        )
    )


def downgrade() -> None:
    """Downgrade schema."""
    connection = op.get_bind()
    referenced_roles = connection.execute(
        sa.text(
            """
            SELECT COUNT(*)
            FROM users
            JOIN roles ON roles.id_role = users.id_role
            WHERE roles.name IN ('manager', 'employee')
            """
        )
    ).scalar_one()

    if referenced_roles:
        raise RuntimeError(
            "Cannot remove manager and employee roles while users reference them"
        )

    connection.execute(
        sa.text(
            "DELETE FROM roles WHERE name IN ('manager', 'employee')"
        )
    )
