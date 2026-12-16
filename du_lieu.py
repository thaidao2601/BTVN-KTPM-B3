"""Mỗi chương trình có một tệp SQLite riêng để lưu thông báo đã xử lý."""

import sqlite3
from pathlib import Path


def mo_db(ten):
    Path("du_lieu").mkdir(exist_ok=True)
    db = sqlite3.connect(f"du_lieu/{ten}.db")
    db.row_factory = sqlite3.Row
    db.execute("""
        CREATE TABLE IF NOT EXISTS dang_ky (
            ma_tb TEXT PRIMARY KEY,
            ma_sv TEXT NOT NULL,
            ma_mon TEXT NOT NULL,
            tin_chi INTEGER NOT NULL
        )
    """)
    return db


def luu_moi(db, tb):
    # Khóa chính ma_tb ngăn cùng một thông báo được lưu hai lần.
    ket_qua = db.execute("""
        INSERT INTO dang_ky (ma_tb, ma_sv, ma_mon, tin_chi)
        VALUES (:ma_tb, :ma_sv, :ma_mon, :tin_chi)
        ON CONFLICT(ma_tb) DO NOTHING
    """, tb)
    return ket_qua.rowcount == 1
