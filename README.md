# Thông báo đăng ký môn học với RabbitMQ

[Báo cáo trả lời 5 câu hỏi](output/pdf/Bao_cao_RabbitMQ.pdf) · [Ảnh minh chứng](minh_chung)

## Chạy nhanh trên Windows

1. Tải bài từ GitHub bằng **Code → Download ZIP** rồi giải nén, hoặc dùng `git clone`. Cài Python 3 có lệnh `python` (đã thử với Python 3.12) và mở Docker Desktop.
2. Nhấp đúp **chay.bat** trong thư mục bài. Tệp này chuẩn bị môi trường Python, cài Pika nếu thiếu, khởi động RabbitMQ và mở ba cửa sổ nhận tin.
3. Đợi cả ba cửa sổ hiện **Đang nghe**. Tại cửa sổ Đăng ký, nhập lệnh sau.

```bat
python dang_ky.py SV01 KTPM 3
```

Email in xác nhận cho SV01, Học phí in 1.500.000 đồng và Thời khóa biểu thêm môn KTPM. Đơn giá là **500.000 đồng/tín chỉ**.

## Chạy lại 5 tình huống trong báo cáo

**Câu 1.** Chạy ví dụ trên một lần. So sánh mã sinh viên và mã môn ở ba cửa sổ.

**Câu 2.** Để nguyên các cửa sổ trên. Từ cửa sổ Đăng ký, mở thêm nhóm dùng chung một hàng đợi bằng lệnh sau.

```bat
start "Thu cau 2" cmd /c chay.bat chung
```

Khi cả ba bên nhận mới hiện `dang_ky_chung -> chung`, gửi ba thông báo.

```bat
python dang_ky.py SV02 CSDL 3 --chung
python dang_ky.py SV02 MMT 3 --chung
python dang_ky.py SV02 HDH 3 --chung
```

Mỗi tin được một bên xử lý. Đóng nhóm cửa sổ vừa mở và quay về nhóm ban đầu. Các câu sau dùng hàng đợi riêng, bỏ tùy chọn `--chung`.

**Câu 3.** Nhấn `Ctrl+C` tại cửa sổ Học phí. Trong cửa sổ Đăng ký, gửi 5 môn.

```bat
python dang_ky.py SV03 CSDL 3
python dang_ky.py SV03 MMT 3
python dang_ky.py SV03 HDH 3
python dang_ky.py SV03 TA 2
python dang_ky.py SV03 PLDC 2
```

Mở [RabbitMQ Management](http://localhost:15672) với tài khoản và mật khẩu đều là `guest`. Trong **Queues and Streams**, hàng đợi `hoc_phi` sẽ có 5 tin ở cột **Ready**. Chạy `python hoc_phi.py` trong cửa sổ Học phí. Sau khi nhận đủ 5 tin, tổng là 6.500.000 đồng.

**Câu 4.** Tại cửa sổ Đăng ký, chạy `start "Thong ke" cmd /k python thong_ke.py`. Đợi hiện **Đang nghe** rồi gửi hai lệnh sau từ cửa sổ Đăng ký.

```bat
python dang_ky.py SV04 CTDL 3
python dang_ky.py SV05 CTDL 3
```

Sĩ số CTDL tăng từ 1 lên 2. Thống kê chỉ nhận các tin phát sau khi hàng đợi của nó được gắn vào exchange.

**Câu 5.** Gửi `python dang_ky.py SV06 LTWEB 3`. Để kiểm tra sau khi khởi động lại, nhấn `Ctrl+C` ở Học phí rồi chạy lại `python hoc_phi.py`. Tại cửa sổ Đăng ký, nhập lệnh sau.

```bat
python dang_ky.py --gui-lai
```

Học phí bỏ qua mã trùng, tổng vẫn là 1.500.000 đồng. Để gửi lại một tin cũ hơn, thêm mã 32 ký tự đã in ở cuối dòng vào sau `--gui-lai`.

**Lưu ý.** Mỗi lệnh đăng ký mới tạo một mã thông báo mới, kể cả khi nhập lại cùng sinh viên và môn. Muốn kiểm tra trùng phải dùng `--gui-lai`. Khi làm lại bài, dùng mã sinh viên mới để dễ đối chiếu vì dữ liệu SQLite vẫn còn trong `du_lieu/`.

## Cách hoạt động

- `dang_ky.py` lưu mã thông báo, mã sinh viên, mã môn và số tín chỉ rồi gửi JSON đến exchange `dang_ky`.
- `rabbit.py` khai báo exchange kiểu fanout. Mỗi chương trình nhận tự gắn hàng đợi của mình vào exchange. Hãy mở đủ các bên nhận trước lần gửi đầu tiên.
- `du_lieu.py` dùng mã thông báo làm khóa chính trong từng tệp SQLite. Khi ghi xong, bên nhận mới xác nhận với RabbitMQ.
- `gui_email.py` in thông báo mô phỏng gửi email. `hoc_phi.py` và `thoi_khoa_bieu.py` tính tiền và liệt kê môn riêng cho từng sinh viên. `thong_ke.py` là chương trình thêm cho câu 4.

Ảnh trong báo cáo chụp nhật ký tổng hợp từ các chương trình khi chạy thử. Dòng RabbitMQ cho biết số bên nhận và số tin chờ. Các dòng kiểm tra dùng dữ liệu SQLite hoặc mã kiểm tra SHA-256 của tệp Đăng ký. Khi chạy thủ công, mỗi chương trình in kết quả trong cửa sổ riêng.

## Chạy thủ công nếu không dùng chay.bat

Trong thư mục bài, cài Pika và tạo container một lần.

```sh
python -m pip install -r requirements.txt
docker run -d --name btth2-rabbit -p 127.0.0.1:5672:5672 -p 127.0.0.1:15672:15672 rabbitmq:4-management
```

Nếu container đã có, chạy `docker start btth2-rabbit`. Khi RabbitMQ sẵn sàng, mở ba terminal cùng thư mục và chạy mỗi lệnh sau trong một terminal riêng.

```sh
python gui_email.py
python hoc_phi.py
python thoi_khoa_bieu.py
```

Dùng terminal thứ tư để gửi đăng ký. Để thử câu 2 thủ công, thêm `--chung` vào lệnh của cả ba bên nhận và bên gửi.

Khi xong, nhấn `Ctrl+C` để dừng các bên nhận rồi chạy `docker stop btth2-rabbit`.
