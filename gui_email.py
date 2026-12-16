from rabbit import nhan


def gui_email(db, tb):
    print(f"Đã gửi email cho {tb['ma_sv']} về môn {tb['ma_mon']}.")


if __name__ == "__main__":
    nhan("email", gui_email)
