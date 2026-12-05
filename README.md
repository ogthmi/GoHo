# Gõ Hộ (GoHo)

Gõ Hộ giả lập bàn phím để gõ văn bản vào những nơi không cho copy-paste: máy ảo (VMware, VirtualBox, Hyper-V), RDP, Citrix, noVNC, Guacamole...

## Tính năng

- Gửi file vào máy ảo / máy từ xa **đúng từng byte**, chỉ cần bàn phím tiếng Anh: app nén file, mã hoá base64, gõ vào **PowerShell** (Windows) hoặc **Terminal** (Linux), rồi tự giải mã và kiểm tra SHA-256. Tiếng Việt có dấu, CRLF, tab, file nhị phân đều giữ nguyên.
- Nút **Mở**: nạp cả cây thư mục (giữ cấu trúc ở máy đích), hoặc chọn file lẻ ở nhiều thư mục khác nhau (gói vào thư mục `GoHo_<ngày>_<giờ>` ở máy đích). Kéo thả cũng được. Gửi theo đúng thứ tự bạn tích.
- Lọc theo đuôi, tên file hoặc mẫu: `py, yaml, Jenkinsfile, *config*`.
- Dữ liệu luôn gửi 2 lần, mỗi dòng có mã kiểm tra. Còn thiếu dòng thì máy ảo báo số dòng và chờ, bấm **Gửi lại dòng thiếu** để gõ bù.
- Lệnh giải mã chỉ gõ **1 lần cho mỗi máy ảo** (lưu vào `~/.goho3.sh` hoặc `%USERPROFILE%\.goho3.ps1`), các lần sau chỉ gõ một dòng ngắn.
- Rê chuột để tạm dừng, Esc để huỷ (cả khi đang ở cửa sổ máy ảo). Gõ xong có thông báo.
- Thanh menu: Tuỳ chọn (ngôn ngữ, giao diện sáng/tối, cài lại lệnh giải mã), Trợ giúp (phím tắt, hướng dẫn), Giới thiệu.

## Chạy

**Bản portable (khuyên dùng):** chạy `GoHo.exe`, không cần cài Python. Cài đặt được lưu vào `settings.json` nằm cạnh file exe.

**Từ mã nguồn:**

```bat
pip install -r requirements.txt
run.bat            :: hoặc: python main.py
```

## Đóng gói thành file exe

Bấm đúp `build.bat`, hoặc chạy `python build.py`. File chạy sẽ nằm ở `dist\GoHo.exe`.

## Lưu ý khi dùng

- Chuyển Unikey / EVKey trên máy này sang **E** trước khi gõ.
- Gửi sang một máy ảo khác lần đầu: chọn **Tuỳ chọn → Cài lại lệnh giải mã ở lần gõ tới**.
- Kiểm tra lệnh giải mã trên máy này: chạy `tools\selftest_exact.bat`.

## Cấu trúc mã nguồn

```
main.py                  điểm khởi chạy (mở giao diện)
build.py / build.bat     đóng gói exe bằng PyInstaller
goho/
  app_info.py            tên app, phiên bản (đổi tên app ở đây)
  i18n.py                chuỗi giao diện tiếng Việt / tiếng Anh
  settings.py            lưu / đọc cài đặt
  core/                  phần lõi, không phụ thuộc giao diện
    transfer.py          đóng gói file + lệnh giải mã PowerShell / sh
    keyboard.py          gửi phím (SendInput kèm mã quét)
    session.py           máy trạng thái: chờ, gõ, tạm dừng, xong
    files.py             đọc file, lọc file
    ime.py               phát hiện Unikey / EVKey
    winapi.py            cửa sổ đang chọn, phím Esc toàn cục, thanh tiêu đề tối
  gui/                   giao diện PyQt5
    main_window.py       cửa sổ chính, thanh menu
    file_tree.py         khung file cần gửi (cây thư mục + file lẻ)
    editor_panel.py      khung xem trước
    options_panel.py     khung cài đặt
    dialogs.py           phím tắt, hướng dẫn, giới thiệu
    ime_guard.py         nhắc chuyển Unikey sang E
    typing_worker.py     luồng gõ phím riêng
    theme.py, icons.py   giao diện sáng / tối, icon
tools/
  selftest_exact.py/.bat tự kiểm tra lệnh giải mã trên máy này
```

## Ghi công

Gõ Hộ được phát triển dựa trên [AutoType](https://github.com/p0dalirius/AutoType) của Remi GASCOU (Podalirius). Xem [NOTICE.md](NOTICE.md).
