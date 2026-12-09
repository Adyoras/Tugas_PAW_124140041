import argparse

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database import engine
from app.models import Matkul


def tampilkan_matkul(session: Session) -> None:
    courses = session.scalars(
        select(Matkul).where(Matkul.sks == 3).order_by(Matkul.nama)
    ).all()
    for course in courses:
        print(f"{course.nama} — {course.kode} ({course.sks} SKS)")


def main() -> None:
    parser = argparse.ArgumentParser(description="Latihan SQLAlchemy P12")
    parser.add_argument(
        "--insert-demo",
        action="store_true",
        help="tambahkan satu mata kuliah contoh sebelum menampilkan daftar",
    )
    parser.add_argument(
        "--without-commit",
        action="store_true",
        help="uji transaksi tanpa commit; data tidak tersimpan setelah sesi ditutup",
    )
    args = parser.parse_args()

    demo_code = "IF25-22061" if args.without_commit else "IF25-22060"
    with Session(engine) as session:
        if args.insert_demo:
            course = session.scalar(select(Matkul).where(Matkul.kode == demo_code))
            if course is None:
                session.add(
                    Matkul(
                        kode=demo_code,
                        nama="Pemrograman Basis Data",
                        sks=3,
                        deskripsi="Mata kuliah contoh untuk latihan transaksi.",
                    )
                )
                if args.without_commit:
                    session.flush()
                    print("Data ditambahkan dalam transaksi, tetapi belum di-commit.")
                else:
                    session.commit()
                    print("Mata kuliah contoh berhasil disimpan dengan commit.")
            else:
                print("Mata kuliah contoh sudah ada di database.")

        tampilkan_matkul(session)

    if args.without_commit:
        with Session(engine) as session:
            saved = session.scalar(select(Matkul).where(Matkul.kode == demo_code))
            print("Ditemukan setelah sesi ditutup:", saved is not None)


if __name__ == "__main__":
    main()
