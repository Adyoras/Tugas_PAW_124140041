"""Create product categories and items for the Oda-Ading POS case study.

Revision ID: 20261210_02
Revises: 20261209_01
"""
from alembic import op
import sqlalchemy as sa

revision = "20261210_02"
down_revision = "20261209_01"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "kategori",
        sa.Column("id", sa.Integer(), primary_key=True, autoincrement=True),
        sa.Column("nama", sa.String(length=80), nullable=False),
        sa.Column("deskripsi", sa.Text(), nullable=True),
        sa.UniqueConstraint("nama", name="uq_kategori_nama"),
    )
    op.create_table(
        "item",
        sa.Column("id", sa.Integer(), primary_key=True, autoincrement=True),
        sa.Column("kode", sa.String(length=20), nullable=False),
        sa.Column("nama", sa.String(length=120), nullable=False),
        sa.Column("kategori_id", sa.Integer(), nullable=False),
        sa.Column("harga", sa.Numeric(precision=12, scale=2), nullable=False),
        sa.Column("stok", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("deskripsi", sa.Text(), nullable=True),
        sa.CheckConstraint("harga >= 0", name="ck_item_harga_nonnegative"),
        sa.CheckConstraint("stok >= 0", name="ck_item_stok_nonnegative"),
        sa.ForeignKeyConstraint(
            ["kategori_id"], ["kategori.id"], ondelete="RESTRICT"
        ),
        sa.UniqueConstraint("kode", name="uq_item_kode"),
    )


def downgrade() -> None:
    op.drop_table("item")
    op.drop_table("kategori")
