"""fix_supervisor_working_days_column_size

Revision ID: d005f822b67e
Revises: 6486735efe5f
Create Date: 2025-11-11 14:55:44.037755

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = 'd005f822b67e'
down_revision = '6486735efe5f'
branch_labels = None
depends_on = None


def upgrade() -> None:
    # Fix working_days column size in supervisors table
    op.alter_column('supervisors', 'working_days',
                    type_=sa.String(200),
                    existing_type=sa.String(50))


def downgrade() -> None:
    # Revert working_days column size
    op.alter_column('supervisors', 'working_days',
                    type_=sa.String(50),
                    existing_type=sa.String(200))