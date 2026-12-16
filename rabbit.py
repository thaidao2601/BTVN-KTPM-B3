"""Phần kết nối RabbitMQ dùng chung cho các chương trình."""

import argparse
import json

import pika

from du_lieu import luu_moi, mo_db


def tham_so():
    parser = argparse.ArgumentParser()
    parser.add_argument("--chung", action="store_true",
                        help="Dùng chung một hàng đợi để thử câu 2")
    return parser


def ket_noi():
    try:
        return pika.BlockingConnection(pika.ConnectionParameters("127.0.0.1"))
    except pika.exceptions.AMQPConnectionError:
        raise SystemExit("Chưa kết nối được RabbitMQ. Hãy kiểm tra cổng 5672.")


def tao_exchange(kenh, chung):
    ten = "dang_ky_chung" if chung else "dang_ky"
    kenh.exchange_declare(exchange=ten, exchange_type="fanout", durable=True)
    return ten


def nhan(ten, xu_ly):
    chung = tham_so().parse_args().chung
    hang_doi = "chung" if chung else ten
    db = mo_db(ten + "_chung" if chung else ten)

    def khi_nhan(kenh, thong_tin, thuoc_tinh, noi_dung):
        tb = json.loads(noi_dung)
        with db:
            if luu_moi(db, tb):
                xu_ly(db, tb)
            else:
                print(f"Bỏ qua thông báo trùng {tb['ma_tb']} ({tb['ma_mon']}).")
        # Chỉ xác nhận sau khi SQLite đã ghi thành công.
        kenh.basic_ack(delivery_tag=thong_tin.delivery_tag)

    with ket_noi() as ket_noi_mq:
        kenh = ket_noi_mq.channel()
        exchange = tao_exchange(kenh, chung)
        kenh.queue_declare(queue=hang_doi, durable=True)
        kenh.queue_bind(queue=hang_doi, exchange=exchange)
        kenh.basic_qos(prefetch_count=1)
        kenh.basic_consume(queue=hang_doi, on_message_callback=khi_nhan, auto_ack=False)
        print(f"Đang nghe {exchange} -> {hang_doi}")
        try:
            kenh.start_consuming()
        except KeyboardInterrupt:
            kenh.stop_consuming()
