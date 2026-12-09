"""Create the initial mata kuliah table.

Revision ID: 20261208_00
Revises:
"""
from alembic import op
import sqlalchemy as sa

revision = "20261208_00"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "matkul",
        sa.Column("id", sa.Integer(), primary_key=True, autoincrement=True),
        sa.Column("kode", sa.String(length=12), nullable=False),
        sa.Column("nama", sa.Text(), nullable=False),
        sa.Column("sks", sa.Integer(), nullable=False),
        sa.CheckConstraint("sks BETWEEN 1 AND 6", name="ck_matkul_sks"),
        sa.UniqueConstraint("kode", name="uq_matkul_kode"),
    )


def downgrade() -> None:
    op.drop_table("matkul")
