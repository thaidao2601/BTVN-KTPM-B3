@echo off
setlocal
cd /d "%~dp0"
chcp 65001 >nul
set PYTHONUTF8=1
docker info >nul 2>&1
if errorlevel 1 (
    echo Hãy mở Docker Desktop, đợi Docker chạy xong rồi thử lại.
    goto loi
)

if not exist ".venv\Scripts\python.exe" (
    python -m venv .venv
    if errorlevel 1 goto loi
)
call .venv\Scripts\activate.bat
if errorlevel 1 goto loi
python -m pip show pika >nul 2>&1
if errorlevel 1 (
    python -m pip install -r requirements.txt
    if errorlevel 1 goto loi
)

echo Đang khởi động RabbitMQ...
docker container inspect btth2-rabbit >nul 2>&1
if errorlevel 1 (
    docker run -d --name btth2-rabbit -p 127.0.0.1:5672:5672 -p 127.0.0.1:15672:15672 rabbitmq:4-management
) else (
    docker start btth2-rabbit
)
if errorlevel 1 goto loi
python -c "import pika; pika.BlockingConnection(pika.ConnectionParameters('127.0.0.1', connection_attempts=30, retry_delay=1)).close()"
if errorlevel 1 goto loi

set "tuy_chon="
if /i "%~1"=="chung" set "tuy_chon=--chung"
start "Email" cmd /k python gui_email.py %tuy_chon%
start "Hoc phi" cmd /k python hoc_phi.py %tuy_chon%
start "Thoi khoa bieu" cmd /k python thoi_khoa_bieu.py %tuy_chon%
title Dang ky mon hoc
echo Đợi cả 3 cửa sổ hiện "Đang nghe" rồi nhập lệnh tại đây.
echo Đăng ký mới:  python dang_ky.py SV01 KTPM 3 %tuy_chon%
echo Gửi lại:      python dang_ky.py %tuy_chon% --gui-lai
cmd /k
exit /b 0

:loi
echo Kiểm tra Docker Desktop, Python 3 và hướng dẫn trong README.md.
pause
exit /b 1
