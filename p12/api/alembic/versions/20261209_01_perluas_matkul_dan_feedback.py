"""Add course description and AI feedback storage.

Revision ID: 20261209_01
Revises: 20261208_00
"""
from alembic import op
import sqlalchemy as sa

revision = "20261209_01"
down_revision = "20261208_00"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column("matkul", sa.Column("deskripsi", sa.Text(), nullable=True))
    op.create_table(
        "umpan_balik",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("fitur", sa.String(length=40), nullable=False),
        sa.Column("berguna", sa.Boolean(), nullable=False),
        sa.Column("dibuat_pada", sa.DateTime(timezone=True), nullable=False),
    )


def downgrade() -> None:
    op.drop_table("umpan_balik")
    op.drop_column("matkul", "deskripsi")
