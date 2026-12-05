# Display languages: Vietnamese (vi) and English (en).
# When adding a string, add the same key to both tables.

LANGUAGES = {"vi": "Tiếng Việt", "en": "English"}

STRINGS = {
    "vi": {
        "subtitle": "Gõ hộ bạn ở những nơi không dán được",
        "language": "Ngôn ngữ",
        "theme": "Giao diện",
        "theme_system": "Theo hệ thống",
        "theme_light": "Sáng",
        "theme_dark": "Tối",

        # Menu bar
        "menu_prefs": "&Tuỳ chọn",
        "menu_help": "Trợ &giúp",
        "menu_about": "Giới t&hiệu",
        "act_reinstall": "Cài lại lệnh giải mã ở lần gõ tới",
        "reinstall_done": "Lần gõ tới sẽ gõ kèm lệnh giải mã (dùng khi gửi sang máy ảo mới).",
        "act_shortcuts": "Phím tắt",
        "act_guide": "Hướng dẫn sử dụng",
        "about_title": "Giới thiệu {app}",
        "about_body": "<h2 style='margin:0'>{app}</h2><p style='margin-top:2px'>{subtitle} · phiên bản {version}</p>"
                      "<p>{desc}</p>"
                      "<p>Gửi file vào máy ảo / máy từ xa <b>đúng từng byte</b> chỉ bằng bàn phím tiếng Anh: "
                      "app nén, mã hoá base64, gõ vào PowerShell / Terminal rồi tự giải mã, kiểm tra SHA-256.</p>"
                      "<p>Phát triển dựa trên <a href='{url}'>{original}</a>.</p>",
        "shortcuts_title": "Phím tắt",
        "shortcuts": [
            ("Ctrl+Enter", "Bắt đầu gõ"),
            ("Esc", "Huỷ (dùng được cả khi đang ở cửa sổ máy ảo)"),
            ("Rê chuột", "Tạm dừng; để yên chuột thì đếm ngược rồi gõ tiếp"),
            ("Ctrl+O", "Mở thư mục"),
            ("Ctrl+Shift+O", "Chọn file (thêm file từ nhiều thư mục)"),
            ("Ctrl+R", "Gửi lại dòng thiếu"),
            ("Ctrl+F", "Tới ô lọc file"),
            ("Ctrl + / Ctrl −", "Phóng to / thu nhỏ chữ khung xem trước"),
            ("F1", "Hướng dẫn sử dụng"),
        ],
        "guide_title": "Hướng dẫn sử dụng",
        "guide_body": (
            "<h3>Gửi file vào máy ảo</h3><ol>"
            "<li>Trong máy ảo: mở <b>PowerShell</b> (Windows) hoặc <b>Terminal</b> (Linux), "
            "<code>cd</code> tới thư mục muốn nhận file.</li>"
            "<li>Trong Gõ Hộ: bấm <b>Mở</b> → <b>Thư mục…</b> để nạp cả cây thư mục, hoặc <b>Chọn file…</b> "
            "để thêm file (bấm nhiều lần để lấy file ở nhiều thư mục khác nhau). "
            "Tích các file cần gửi. Không tích gì thì gửi nội dung đang hiện ở khung bên phải.</li>"
            "<li>Chọn <b>Máy đích</b> (Windows / Linux) và tốc độ.</li>"
            "<li>Bấm <b>Bắt đầu gõ</b>, rồi bấm vào cửa sổ PowerShell / Terminal trong lúc đếm ngược. "
            "Đừng chạm chuột trong lúc gõ (rê chuột là tạm dừng). Bấm Esc để huỷ.</li>"
            "<li>Gõ xong, app hiện thông báo. Xem kết quả trong máy ảo.</li></ol>"
            "<h3>Kết quả trong máy ảo</h3><ul>"
            "<li><b>GOHO OK</b>: file đã đúng từng byte. File trùng tên sẽ bị ghi đè.</li>"
            "<li><b>GOHO MISSING LINES: 3 17</b>: lệnh giải mã đang chờ. Bấm <b>Gửi lại dòng thiếu</b>, nhập 3 17.</li>"
            "<li><b>GOHO ERROR: decoder not installed here</b>: máy ảo này chưa được cài, xem phần dưới.</li></ul>"
            "<h3>Lệnh giải mã</h3>"
            "<p>Lần đầu, app gõ kèm lệnh giải mã và lưu nó vào thư mục nhà của máy ảo "
            "(<code>%USERPROFILE%\\.goho{v}.ps1</code> hoặc <code>~/.goho{v}.sh</code>). Các lần sau, kể cả cửa sổ mới, "
            "app chỉ gõ một dòng ngắn. Khi gửi sang <b>máy ảo khác</b>, chọn "
            "<b>Tuỳ chọn → Cài lại lệnh giải mã ở lần gõ tới</b>.</p>"
            "<h3>Lọc file</h3><p>Gõ đuôi file, tên file hoặc mẫu, cách nhau bằng dấu phẩy: "
            "<code>py, yaml, Jenkinsfile, *config*</code>.</p>"
            "<h3>Lưu ý</h3><ul><li>Unikey / EVKey trên máy này phải để <b>E</b> (tiếng Anh).</li>"
            "<li>Dữ liệu luôn được gửi 2 lần và mỗi dòng có mã kiểm tra, nên có rơi vài chữ thì file vẫn đúng.</li></ul>"),

        # Files pane
        "folder_title": "File cần gửi",
        "open": "Mở",
        "open_folder": "Thư mục…",
        "open_files": "Chọn file…",
        "filter_ph": "Lọc: py, yaml, Jenkinsfile, *config* (để trống = tất cả)",
        "clear_selection": "Bỏ chọn hết",
        "clear_all": "Làm trống",
        "none_selected": "Chưa chọn file nào",
        "n_selected": "Đã chọn {n} file",
        "loose_group": "File lẻ → gói vào thư mục GoHo_<ngày>_<giờ> ở máy đích",
        "folder_hint": "Bấm Mở để nạp thư mục hoặc chọn file (kéo thả vào đây cũng được). "
                       "Tích file theo thứ tự muốn gửi; tích thư mục là chọn cả thư mục.",

        "content_title": "Xem trước",
        "editor_ph": "Bấm vào một file bên trái để xem. Không tích file nào thì nội dung ở đây được gửi thành 1 file.",
        "binary_preview": "(File nhị phân, {size} byte: không xem được nhưng vẫn gửi đúng từng byte.)",

        # Settings
        "settings_title": "Cài đặt",
        "delay": "Chờ trước khi gõ",
        "seconds": " giây",
        "speed": "Tốc độ",
        "cps": " ký tự/giây",
        "preset_safe": "An toàn",
        "preset_fast": "Nhanh",
        "preset_max": "Rất nhanh",
        "preset_custom": "Tuỳ chỉnh",
        "speed_tip": "Dữ liệu được gửi 2 lần và mỗi dòng có mã kiểm tra, nên có thể gõ nhanh.\n"
                     "Nếu máy ảo hay báo GOHO MISSING LINES thì giảm tốc độ.",
        "target": "Máy đích",
        "target_windows": "Windows (gõ vào PowerShell)",
        "target_linux": "Linux (gõ vào Terminal)",
        "target_tip": "Hệ điều hành của máy ảo / máy từ xa. Bấm vào cửa sổ PowerShell (Windows) hoặc Terminal (Linux) "
                      "trong máy đó trước khi app bắt đầu gõ.",

        # Status
        "ready": "Sẵn sàng",
        "start": "Bắt đầu gõ",
        "cancel": "Huỷ",
        "waiting": "Bắt đầu gõ {name} sau {sec:.1f} giây... Hãy bấm vào nơi cần gõ.",
        "typing": "Đang gõ {name}: {pos}/{total} ký tự. Rê chuột để tạm dừng, Esc để huỷ.",
        "exact_hint": "(Phải là cửa sổ PowerShell / Terminal trong máy ảo.)",
        "exact_info": "{files} file, {raw} byte → cần gõ {typed} ký tự.",
        "seg_install": "lệnh giải mã (cài 1 lần)",
        "seg_boot": "lệnh gọi",
        "seg_data": "dữ liệu",
        "seg_resend": "dòng gửi lại",
        "resend": "Gửi lại dòng thiếu…",
        "resend_tip": "Khi máy ảo báo \"GOHO MISSING LINES: 3 17\" và đang chờ, chỉ gõ lại các dòng đó.",
        "resend_title": "Gửi lại dòng thiếu",
        "resend_prompt": "Nhập các số dòng máy ảo báo thiếu (ví dụ: 3 17 42).\n"
                         "Sau khi bấm OK, bấm vào cửa sổ máy ảo trong lúc đếm ngược.",
        "resend_none": "Không có số dòng hợp lệ (từ 0 đến {n}).",
        "done": "Đã gõ xong.",
        "done_title": "Gõ xong",
        "done_body": "Đã gõ xong {what}.\n\nXem trong máy ảo:\n"
                     "• GOHO OK: file đã đúng từng byte.\n"
                     "• GOHO MISSING LINES: ...: bấm \"Gửi lại dòng thiếu\".\n"
                     "• GOHO ERROR: decoder not installed here: chọn Tuỳ chọn → Cài lại lệnh giải mã, rồi gõ lại.",
        "done_what_files": "{n} file",
        "done_what_resend": "{n} dòng gửi lại",
        "cancelled": "Đã huỷ. Trong máy ảo, bấm Ctrl+C để thoát lệnh đang chờ.",
        "failsafe": "Đã dừng vì chuột chạm góc màn hình (failsafe). Trong máy ảo, bấm Ctrl+C để thoát lệnh đang chờ.",

        "ime_running": "{names} đang chạy. Nếu đang bật tiếng Việt (V), hãy chuyển sang E trước khi gõ (Ctrl+Shift hoặc Alt+Z).",
        "ime_per_app": "Unikey đang bật \"Bật/Tắt theo từng ứng dụng\": hãy chuyển sang E ngay trong cửa sổ cần gõ (vd. cửa sổ máy ảo), chuyển ở đây không có tác dụng.",
        "ime_hide": "Đã hiểu",
        "ime_never": "Không nhắc nữa",

        "error": "Lỗi",
        "err_read": "Không đọc được file:\n{err}",
        "nothing_to_type": "Không có gì để gửi. Hãy tích file bên trái hoặc nhập nội dung.",
    },
    "en": {
        "subtitle": "Types for you where pasting isn't possible",
        "language": "Language",
        "theme": "Theme",
        "theme_system": "Follow system",
        "theme_light": "Light",
        "theme_dark": "Dark",

        "menu_prefs": "&Preferences",
        "menu_help": "&Help",
        "menu_about": "&About",
        "act_reinstall": "Reinstall the decoder on next run",
        "reinstall_done": "The next run will also type the decoder (use this for a new VM).",
        "act_shortcuts": "Keyboard shortcuts",
        "act_guide": "User guide",
        "about_title": "About {app}",
        "about_body": "<h2 style='margin:0'>{app}</h2><p style='margin-top:2px'>{subtitle} · version {version}</p>"
                      "<p>{desc}</p>"
                      "<p>Sends files into a VM / remote machine <b>byte for byte</b> using only an English keyboard: "
                      "it compresses, base64-encodes, types into PowerShell / Terminal, then decodes and checks SHA-256.</p>"
                      "<p>Based on <a href='{url}'>{original}</a>.</p>",
        "shortcuts_title": "Keyboard shortcuts",
        "shortcuts": [
            ("Ctrl+Enter", "Start typing"),
            ("Esc", "Cancel (works even while the VM window is focused)"),
            ("Move mouse", "Pause; keep the mouse still to count down and resume"),
            ("Ctrl+O", "Open folder"),
            ("Ctrl+Shift+O", "Choose files (add files from several folders)"),
            ("Ctrl+R", "Resend missing lines"),
            ("Ctrl+F", "Go to the file filter"),
            ("Ctrl + / Ctrl −", "Zoom the preview in / out"),
            ("F1", "User guide"),
        ],
        "guide_title": "User guide",
        "guide_body": (
            "<h3>Sending files into a VM</h3><ol>"
            "<li>In the VM: open <b>PowerShell</b> (Windows) or a <b>Terminal</b> (Linux) and "
            "<code>cd</code> to the folder that should receive the files.</li>"
            "<li>In Gõ Hộ: click <b>Open</b> → <b>Folder…</b> to load a folder tree, or <b>Choose files…</b> "
            "to add files (repeat to pick files from different folders). "
            "Tick the files to send. If nothing is ticked, the content in the right pane is sent.</li>"
            "<li>Pick the <b>Target</b> (Windows / Linux) and the speed.</li>"
            "<li>Click <b>Start typing</b>, then click into the PowerShell / Terminal window during the countdown. "
            "Don't touch the mouse while typing (moving it pauses). Press Esc to cancel.</li>"
            "<li>When typing ends, a message pops up. Check the result in the VM.</li></ol>"
            "<h3>Results in the VM</h3><ul>"
            "<li><b>GOHO OK</b>: the files are byte-exact. Files with the same name are overwritten.</li>"
            "<li><b>GOHO MISSING LINES: 3 17</b>: the decoder is waiting. Click <b>Resend missing lines</b> and enter 3 17.</li>"
            "<li><b>GOHO ERROR: decoder not installed here</b>: this VM has no decoder yet, see below.</li></ul>"
            "<h3>The decoder</h3>"
            "<p>On the first run the app also types the decoder and saves it in the VM's home folder "
            "(<code>%USERPROFILE%\\.goho{v}.ps1</code> or <code>~/.goho{v}.sh</code>). Later runs, even in a new window, "
            "type only one short line. When sending to <b>another VM</b>, choose "
            "<b>Preferences → Reinstall the decoder on next run</b>.</p>"
            "<h3>File filter</h3><p>Enter extensions, file names or patterns, separated by commas: "
            "<code>py, yaml, Jenkinsfile, *config*</code>.</p>"
            "<h3>Notes</h3><ul><li>Unikey / EVKey on this machine must be in <b>E</b> (English) mode.</li>"
            "<li>Data is always sent twice and every line has a checksum, so a few dropped characters don't matter.</li></ul>"),

        "folder_title": "Files to send",
        "open": "Open",
        "open_folder": "Folder…",
        "open_files": "Choose files…",
        "filter_ph": "Filter: py, yaml, Jenkinsfile, *config* (empty = all)",
        "clear_selection": "Clear selection",
        "clear_all": "Clear list",
        "none_selected": "No file selected",
        "n_selected": "{n} file(s) selected",
        "loose_group": "Loose files → packed into folder GoHo_<date>_<time> on the target",
        "folder_hint": "Click Open to load a folder or choose files (drag and drop works too). "
                       "Tick files in the order you want them sent; ticking a folder selects all of it.",

        "content_title": "Preview",
        "editor_ph": "Click a file on the left to preview it. If no file is ticked, the content here is sent as one file.",
        "binary_preview": "(Binary file, {size} bytes: can't be previewed but is still sent byte for byte.)",

        "settings_title": "Settings",
        "delay": "Delay before typing",
        "seconds": " s",
        "speed": "Speed",
        "cps": " chars/s",
        "preset_safe": "Safe",
        "preset_fast": "Fast",
        "preset_max": "Very fast",
        "preset_custom": "Custom",
        "speed_tip": "Data is sent twice and every line has a checksum, so you can type fast.\n"
                     "Lower the speed if the VM often reports GOHO MISSING LINES.",
        "target": "Target",
        "target_windows": "Windows (type into PowerShell)",
        "target_linux": "Linux (type into Terminal)",
        "target_tip": "Operating system of the VM / remote machine. Click into a PowerShell (Windows) or Terminal (Linux) "
                      "window there before typing starts.",

        "ready": "Ready",
        "start": "Start typing",
        "cancel": "Cancel",
        "waiting": "Typing {name} in {sec:.1f} s... Click where the text should go.",
        "typing": "Typing {name}: {pos}/{total} characters. Move the mouse to pause, Esc to cancel.",
        "exact_hint": "(Must be a PowerShell / Terminal window in the VM.)",
        "exact_info": "{files} file(s), {raw} bytes → {typed} characters to type.",
        "seg_install": "decoder (one-time install)",
        "seg_boot": "call line",
        "seg_data": "data",
        "seg_resend": "resent lines",
        "resend": "Resend missing lines…",
        "resend_tip": "When the VM shows \"GOHO MISSING LINES: 3 17\" and is waiting, retype only those lines.",
        "resend_title": "Resend missing lines",
        "resend_prompt": "Enter the line numbers the VM reported missing (e.g. 3 17 42).\n"
                         "After OK, click into the VM window during the countdown.",
        "resend_none": "No valid line numbers (0 to {n}).",
        "done": "Done typing.",
        "done_title": "Done",
        "done_body": "Finished typing {what}.\n\nCheck the VM:\n"
                     "• GOHO OK: the files are byte-exact.\n"
                     "• GOHO MISSING LINES: ...: click \"Resend missing lines\".\n"
                     "• GOHO ERROR: decoder not installed here: choose Preferences → Reinstall the decoder, then retry.",
        "done_what_files": "{n} file(s)",
        "done_what_resend": "{n} resent line(s)",
        "cancelled": "Cancelled. In the VM, press Ctrl+C to exit the waiting command.",
        "failsafe": "Stopped because the mouse hit a screen corner (failsafe). In the VM, press Ctrl+C to exit the waiting command.",

        "ime_running": "{names} is running. If Vietnamese (V) mode is on, switch to E before typing (Ctrl+Shift or Alt+Z).",
        "ime_per_app": "Unikey has per-app mode on: switch to E inside the target window (e.g. the VM window); switching here has no effect.",
        "ime_hide": "Got it",
        "ime_never": "Don't remind me",

        "error": "Error",
        "err_read": "Could not read the file:\n{err}",
        "nothing_to_type": "Nothing to send. Tick files on the left or enter some content.",
    },
}


class Translator:
    def __init__(self, language="vi"):
        self.language = language if language in STRINGS else "vi"

    def set_language(self, language):
        if language in STRINGS:
            self.language = language

    def __call__(self, key, **kwargs):
        text = STRINGS[self.language].get(key) or STRINGS["en"].get(key, key)
        return text.format(**kwargs) if kwargs else text
