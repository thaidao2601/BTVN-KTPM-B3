"""Gửi đăng ký mới hoặc gửi lại một thông báo đã lưu."""

import json
from uuid import uuid4

import pika

from du_lieu import luu_moi, mo_db
from rabbit import ket_noi, tao_exchange, tham_so


def main():
    parser = tham_so()
    parser.add_argument("ma_sv", nargs="?")
    parser.add_argument("ma_mon", nargs="?")
    parser.add_argument("tin_chi", type=int, nargs="?")
    parser.add_argument("--gui-lai", nargs="?", const="cuoi", metavar="MA_TB",
                        help="Gửi lại theo mã, mặc định lấy thông báo mới nhất")
    args = parser.parse_args()
    db = mo_db("dang_ky_chung" if args.chung else "dang_ky")

    if args.gui_lai is not None:
        if args.ma_sv is not None:
            parser.error("Khi gửi lại, chỉ cần nhập --gui-lai [MA_TB].")
        if args.gui_lai == "cuoi":
            hang = db.execute("SELECT * FROM dang_ky ORDER BY rowid DESC LIMIT 1").fetchone()
        else:
            hang = db.execute("SELECT * FROM dang_ky WHERE ma_tb = ?", (args.gui_lai,)).fetchone()
        if hang is None:
            parser.error("Không tìm thấy thông báo đã lưu.")
        tb = dict(hang)
    else:
        if not args.ma_sv or not args.ma_mon or not args.tin_chi or args.tin_chi < 1:
            parser.error("Ví dụ đăng ký hợp lệ: python dang_ky.py SV01 KTPM 3")
        tb = {"ma_tb": uuid4().hex, "ma_sv": args.ma_sv,
              "ma_mon": args.ma_mon, "tin_chi": args.tin_chi}
        with db:
            luu_moi(db, tb)

    with ket_noi() as ket_noi_mq:
        kenh = ket_noi_mq.channel()
        exchange = tao_exchange(kenh, args.chung)
        kenh.confirm_delivery()
        try:
            kenh.basic_publish(
                exchange=exchange, routing_key="", body=json.dumps(tb).encode(),
                properties=pika.BasicProperties(delivery_mode=2, content_type="application/json"),
                mandatory=True,
            )
        except pika.exceptions.UnroutableError:
            raise SystemExit("Chưa có hàng đợi. Hãy chạy các bên nhận rồi dùng --gui-lai.")

    hanh_dong = "Gửi lại" if args.gui_lai else "Gửi mới"
    print(f"{hanh_dong} | {tb['ma_sv']} | {tb['ma_mon']} | {tb['tin_chi']} tín chỉ | {tb['ma_tb']}")


if __name__ == "__main__":
    main()
