from rabbit import nhan

DONG_MOI_TIN_CHI = 500_000


def tien(so_tien):
    return f"{so_tien:,}".replace(",", ".") + " đ"


def tinh_hoc_phi(db, tb):
    sv = tb["ma_sv"]
    tong_tc = db.execute(
        "SELECT SUM(tin_chi) FROM dang_ky WHERE ma_sv = ?", (sv,)
    ).fetchone()[0]
    them = tb["tin_chi"] * DONG_MOI_TIN_CHI
    print(f"{sv} | {tb['ma_mon']} | +{tien(them)} | Tổng {tien(tong_tc * DONG_MOI_TIN_CHI)}")


if __name__ == "__main__":
    nhan("hoc_phi", tinh_hoc_phi)
