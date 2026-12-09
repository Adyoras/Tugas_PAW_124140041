"""Add the UTS Nusantara recipe collection.

Revision ID: 20261211_03
Revises: 20261210_02
"""
from alembic import op
import sqlalchemy as sa

revision = "20261211_03"
down_revision = "20261210_02"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.drop_table("item")
    op.drop_table("kategori")
    op.create_table(
        "kategori_resep",
        sa.Column("id", sa.Integer(), primary_key=True, autoincrement=True),
        sa.Column("nama", sa.String(length=80), nullable=False),
        sa.UniqueConstraint("nama", name="uq_kategori_resep_nama"),
    )
    op.create_table(
        "resep",
        sa.Column("id", sa.Integer(), primary_key=True, autoincrement=True),
        sa.Column("judul", sa.String(length=120), nullable=False),
        sa.Column("kategori_id", sa.Integer(), nullable=False),
        sa.Column("daerah_asal", sa.String(length=80), nullable=False),
        sa.Column("waktu_masak", sa.Integer(), nullable=False),
        sa.Column("tingkat_kesulitan", sa.String(length=20), nullable=False),
        sa.CheckConstraint("waktu_masak > 0", name="ck_resep_waktu_masak_positive"),
        sa.CheckConstraint(
            "tingkat_kesulitan IN ('Mudah', 'Sedang', 'Sulit')",
            name="ck_resep_tingkat_kesulitan",
        ),
        sa.ForeignKeyConstraint(["kategori_id"], ["kategori_resep.id"], ondelete="RESTRICT"),
    )
    op.create_index("ix_resep_kategori_id", "resep", ["kategori_id"])

    kategori = sa.table(
        "kategori_resep",
        sa.column("id", sa.Integer()),
        sa.column("nama", sa.String()),
    )
    op.bulk_insert(kategori, [
        {"id": 1, "nama": "Makanan Utama"},
        {"id": 2, "nama": "Kudapan"},
    ])

    resep = sa.table(
        "resep",
        sa.column("id", sa.Integer()),
        sa.column("judul", sa.String()),
        sa.column("kategori_id", sa.Integer()),
        sa.column("daerah_asal", sa.String()),
        sa.column("waktu_masak", sa.Integer()),
        sa.column("tingkat_kesulitan", sa.String()),
    )
    op.bulk_insert(resep, [
        {"id": 1, "judul": "Pempek", "kategori_id": 2, "daerah_asal": "Sumatera Barat", "waktu_masak": 60, "tingkat_kesulitan": "Sedang"},
        {"id": 2, "judul": "Rendang", "kategori_id": 1, "daerah_asal": "Sumatera Selatan", "waktu_masak": 320, "tingkat_kesulitan": "Sulit"},
        {"id": 3, "judul": "Tekwan", "kategori_id": 1, "daerah_asal": "Sumatera Selatan", "waktu_masak": 60, "tingkat_kesulitan": "Sedang"},
        {"id": 4, "judul": "Gulai Ikan Patin", "kategori_id": 1, "daerah_asal": "Jambi", "waktu_masak": 60, "tingkat_kesulitan": "Sedang"},
        {"id": 5, "judul": "Ayam Pop", "kategori_id": 1, "daerah_asal": "Sumatera Barat", "waktu_masak": 60, "tingkat_kesulitan": "Sedang"},
        {"id": 6, "judul": "Seruit", "kategori_id": 1, "daerah_asal": "Lampung", "waktu_masak": 45, "tingkat_kesulitan": "Sedang"},
        {"id": 7, "judul": "Tempoyak Ikan Patin", "kategori_id": 1, "daerah_asal": "Jambi", "waktu_masak": 60, "tingkat_kesulitan": "Sedang"},
        {"id": 8, "judul": "Mie Aceh", "kategori_id": 1, "daerah_asal": "Aceh", "waktu_masak": 45, "tingkat_kesulitan": "Sedang"},
        {"id": 9, "judul": "Soto Medan", "kategori_id": 1, "daerah_asal": "Sumatera Utara", "waktu_masak": 90, "tingkat_kesulitan": "Sedang"},
        {"id": 10, "judul": "Bika Ambon", "kategori_id": 2, "daerah_asal": "Sumatera Utara", "waktu_masak": 90, "tingkat_kesulitan": "Sulit"},
    ])

    if op.get_bind().dialect.name == "postgresql":
        op.execute("SELECT setval(pg_get_serial_sequence('kategori_resep', 'id'), 2)")
        op.execute("SELECT setval(pg_get_serial_sequence('resep', 'id'), 10)")


def downgrade() -> None:
    op.drop_index("ix_resep_kategori_id", table_name="resep")
    op.drop_table("resep")
    op.drop_table("kategori_resep")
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
        sa.ForeignKeyConstraint(["kategori_id"], ["kategori.id"], ondelete="RESTRICT"),
        sa.UniqueConstraint("kode", name="uq_item_kode"),
    )
