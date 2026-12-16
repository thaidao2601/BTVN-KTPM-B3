"""Chương trình bổ sung để kiểm chứng câu 4."""

from rabbit import nhan


def thong_ke(db, tb):
    mon = tb["ma_mon"]
    si_so = db.execute(
        "SELECT COUNT(DISTINCT ma_sv) FROM dang_ky WHERE ma_mon = ?", (mon,)
    ).fetchone()[0]
    print(f"{mon} | Nhận đăng ký của {tb['ma_sv']} | Sĩ số: {si_so} sinh viên")


if __name__ == "__main__":
    nhan("thong_ke", thong_ke)
