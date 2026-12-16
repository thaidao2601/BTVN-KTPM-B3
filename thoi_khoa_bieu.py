from rabbit import nhan


def in_lich(db, tb):
    sv = tb["ma_sv"]
    cac_mon = db.execute(
        "SELECT ma_mon FROM dang_ky WHERE ma_sv = ? ORDER BY rowid", (sv,)
    )
    danh_sach = ", ".join(hang["ma_mon"] for hang in cac_mon)
    print(f"{sv} | Thêm {tb['ma_mon']} | Danh sách môn: {danh_sach}")


if __name__ == "__main__":
    nhan("thoi_khoa_bieu", in_lich)
