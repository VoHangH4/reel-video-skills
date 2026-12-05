---
name: vohang-reel-studio
description: >
  Xưởng sản xuất video dọc 9:16 (1080x1920 @ 30fps) cá nhân hóa cho Võ Hằng · Mẹ Xanh Lá theo hệ màu chuẩn Hướng B Đại Lâm Mộc (Linen #F5F0E6, Kem Sữa Gạo #FCFBF7, Xanh Đại Lâm #1B4332, Chồi Lá #16A34A, Vàng Nắng Sớm #FDE047).
  Hỗ trợ 2 dòng video có mặt thật (Kể chuyện chia sẻ + Hướng dẫn công cụ trực quan góc trái), công tắc đổi cỡ mặt linh hoạt từng cảnh (`speaker_layout`: `hero` / `pip_left` / `bottom_card` / `hidden`), bộ lọc màu 3D LUT `.cube` & trang điểm/gom tóc AI, thao tác trực tiếp trên trình duyệt đã đăng nhập theo giao diện mới nhất tại thời điểm làm, cổng duyệt Bảng Storyboard chụp nguyên khung ghép `1080x1920` trước khi xuất MP4, và kết nối kho Google Drive độc lập `skill-video-vohang/`.
  Kích hoạt khi người dùng nhắn bắt đầu bằng `Video:`, hoặc yêu cầu dựng Reel chia sẻ, dựng Reel hướng dẫn công cụ (ChatGPT, Notion, Canva, Google Sheets, Excel...), hoặc cập nhật kho `skill-video-vohang`.
---

# Võ Hằng Reel Studio (`04-vohang-reel-studio`)

Hệ thống dựng video dọc `9:16` (`1080x1920`, `30 fps`, H.264 + AAC `48 kHz` kèm phụ đề `.srt`) thiết kế riêng cho thương hiệu **`Võ Hằng · Mẹ Xanh Lá`**, tiết kiệm 70% - 80% token suy luận bằng cách đẩy toàn bộ xử lý âm thanh, cắt câu vấp, tra cứu kho Drive và biên dịch giao diện HTML/GSAP sang 6 kịch bản Python cục bộ.

- **Thư mục gốc Skill:** `D:\Antigravity\reel-video-skills\04-vohang-reel-studio`
- **Hồ sơ màu & chữ bắt buộc:** `D:\Antigravity\reel-video-skills\BRAND_KIT_VO_HANG.md` và `resources/brand_kit.json`
- **Kho Google Drive độc lập (tách biệt hoàn toàn với `TeleGravity`):** `skill-video-vohang/` (cấu hình ID lưu tại `resources/drive_config.json`, mục lục nhẹ lưu tại `resources/drive_catalog.json`, bộ nhớ đệm cục bộ tại `D:\Antigravity\reel-video-skills\output\_drive_cache\`)

---

## 6 Quy Tắc Vàng Tiết Kiệm Token & Giữ Chuẩn Thương Hiệu (BẮT BUỘC)

1. **Tuyệt đối KHÔNG tự viết tay hàng trăm dòng HTML/CSS mới cho từng video:** Luôn tạo/cập nhật file gọn nhẹ `<project>/storyboard.json` (~50 - 80 dòng) và gọi `scripts/compile_reel_huong_b.py` để biên dịch ra dự án HyperFrames chuẩn xác trong `0.1 giây`.
2. **Tuyệt đối KHÔNG đọc trực tiếp cả file `drive_catalog.json` (727 dòng) hay `words.json` vào cửa sổ ngữ cảnh:** Chỉ gọi `scripts/query_catalog.py --category ... --query ... --limit 5` để lấy đúng 3 - 5 dòng tài nguyên phù hợp nhất.
3. **Thao tác màn hình thật cập nhật tại thời điểm hiện tại (KHÔNG tự vẽ giao diện giả tạm):**
   - Với video hướng dẫn công cụ Web (`tool_walkthrough_pip` cho ChatGPT, Notion, Google Sheets, Canva, AI Studio...), **bắt buộc ưu tiên gọi 1 Subagent `browser` (`Model: "flash"`)** truy cập trực tiếp vào nền tảng đã đăng nhập sẵn trên trình duyệt của Võ Hằng, thực hiện đúng chuỗi thao tác mà Võ Hằng nói trong video trên **giao diện mới nhất tại thời điểm hiện tại**, ghi lại ảnh chụp màn hình từng bước + tọa độ click thực tế và khai báo vùng che mờ dữ liệu nhạy cảm (`blur_regions`).
   - Nếu nền tảng báo chưa đăng nhập trong cửa sổ Browser Pane: tạm dừng nhắc Võ Hằng đăng nhập 1 lần trực tiếp trên Browser Pane rồi tiếp tục ngay trên tab đó.
   - Chỉ nhận file quay màn hình rời (`screen_video`) khi phần mềm là ứng dụng cài riêng ngoài trình duyệt (ví dụ phần mềm kế toán 1C Desktop).
4. **Cổng duyệt BẮT BUỘC trước khi Render MP4 (`Bảng Storyboard Khung Hình Ghép 9:16`):**
   - Không bao giờ chạy `npx hyperframes render` (mất 2 - 3 phút) khi Võ Hằng chưa duyệt Storyboard.
   - Luôn chạy `scripts/render_storyboard_preview.py` (chỉ mất ~6 giây chụp bằng `hyperframes snapshot`) để xuất file Markdown nhúng **ảnh chụp nguyên khung `1080x1920` đã ghép hoàn chỉnh** của từng phân cảnh (thấy rõ cỡ mặt thật + màn hình thao tác + tiêu đề + phụ đề tô vàng `#FDE047` + bảng kê các đoạn nháp đã cắt) mở ngay cạnh khung chat.
5. **Linh hoạt cỡ mặt `speaker_layout` cho từng phân cảnh:**
   - Trong `storyboard.json`, mỗi cảnh (`scenes[]`) có trường `speaker_layout` độc lập:
     - `"hero"`: Mặt lớn ở trung tâm (`720x945px`) dùng cho mở đầu/chào kết hôm nào quay đủ sáng, thần thái tươi tắn.
     - `"pip_left"`: Mặt thu nhỏ sắc nét ở góc dưới-trái vùng an toàn (`248x326px`) dùng xuyên suốt khi hướng dẫn công cụ hoặc hôm nào quay thiếu sáng.
     - `"bottom_card"`: Mặt ở nửa dưới (`533x700px`) kết hợp thẻ giấy kem nổi nửa trên cho video kể chuyện chia sẻ.
     - `"hidden"`: Tạm ẩn mặt nhường toàn bộ khung cho clip B-roll.
6. **Quy tắc chính tả & ký tự:** Không dùng dấu em-dash (`U+2014`); dùng dấu chấm giữa `·` (`U+00B7`) thay cho `•` khi đi với font `Mali`; luôn ghi nhật ký thay đổi file trong workspace vào `D:\Antigravity\reel-video-skills\CHANGES.log`.

---

## Quy Trình Vận Hành Chuẩn 4 Bước

### Bước 1: Tiếp nhận Video thô & Tách bản nháp `0` Token
1. Xác định nguồn video thô người nói (file đính kèm trong chat, file trong `D:\Antigravity\reel-video-skills\output\`, hoặc kiểm tra thư mục `01_Video_Tho` trên Drive bằng `gdrive readonly ls <video_tho_id>` rồi tải về `output/<YYYYMMDD-slug>/raw/`).
2. Làm mới `PATH` PowerShell và chạy kịch bản tách lời thoại + lọc câu nói lặp tự động:
   ```powershell
   $env:Path = [Environment]::GetEnvironmentVariable("Path","Machine") + ";" + [Environment]::GetEnvironmentVariable("Path","User")
   python "D:\Antigravity\reel-video-skills\04-vohang-reel-studio\scripts\auto_draft_storyboard.py" --raw-video "<duong-dan-video-tho>" --project "D:\Antigravity\reel-video-skills\output\<YYYYMMDD-slug>" --mode "tool_walkthrough_pip" --title "<Tieu-de>"
   ```

### Bước 2: Chuẩn bị Thao tác Thật + Tra Kho Drive + Chụp Bảng Storyboard `9:16`
1. Đọc kết quả tóm tắt gọn từ Bước 1: rà soát sửa các từ tiếng Anh/tên công cụ bị Whisper phiên âm lệch (ví dụ `ChazzBt` -> `ChatGPT`), chọn cụm từ khóa cốt lõi gắn vào trường `"kw"` của `subtitles[]` (tô nền vàng `#FDE047`).
2. **Nếu là video hướng dẫn công cụ (`tool_walkthrough_pip`):** Gọi `invoke_subagent` (`TypeName: "browser"`, `Model: "flash"`) mở trực tiếp nền tảng thực tế đã đăng nhập, thực hiện từng bước đúng theo lời nói của Võ Hằng, chụp ảnh sạch lưu vào `<project>/screens/` và điền tọa độ `zoom`, `highlight_box`, `cursor`, `callout` vào `storyboard.json`.
3. **Tra nhanh Nhạc nền / SFX / Lottie / B-roll từ kho Drive `skill-video-vohang`:**
   ```powershell
   python "D:\Antigravity\reel-video-skills\04-vohang-reel-studio\scripts\query_catalog.py" --category "nhac" --group "piano" --limit 3
   python "D:\Antigravity\reel-video-skills\04-vohang-reel-studio\scripts\query_catalog.py" --category "am thanh" --group "pop" --limit 4
   ```
4. Tải các tài nguyên cần dùng vào bộ nhớ đệm cục bộ (`_drive_cache/`), chạy hậu kỳ người nói mặc định nhanh (`01_Moc_Sang_Am_Nhanh`, ~3 giây) và xuất **Bảng Storyboard Khung Hình Ghép `9:16`** mở cạnh khung chat:
   ```powershell
   python "D:\Antigravity\reel-video-skills\04-vohang-reel-studio\scripts\fetch_drive_assets.py" --storyboard "<project>\storyboard.json"
   python "D:\Antigravity\reel-video-skills\04-vohang-reel-studio\scripts\process_speaker_video.py" --storyboard "<project>\storyboard.json"
   python "D:\Antigravity\reel-video-skills\04-vohang-reel-studio\scripts\render_storyboard_preview.py" --storyboard "<project>\storyboard.json" --artifact-dir "<Artifact Directory Path>"
   ```
5. **DỪNG CHỜ DUYỆT:** Trình bày link Artifact Storyboard cho Võ Hằng kiểm tra nguyên khung ghép `1080x1920` của từng cảnh (cỡ mặt to/nhỏ, chính tả phụ đề, các đoạn vấp đã cắt, lựa chọn Filter).

### Bước 3: Áp chỉnh sửa theo ý Võ Hằng & Kết xuất MP4 Full HD
1. Nếu Võ Hằng yêu cầu đổi sang Filter trang điểm AI (`02_Trang_Diem_Moi_Hong_Gom_Toc` hoặc `03_Ro_Net_Cong_So`), chạy lại `process_speaker_video.py` bằng môi trường Python 3.11 + `mediapipe<0.10.22`:
   ```powershell
   uv run --python 3.11 --with "mediapipe<0.10.22" --with opencv-python python "D:\Antigravity\reel-video-skills\04-vohang-reel-studio\scripts\process_speaker_video.py" --storyboard "<project>\storyboard.json" --filter-override "02_Trang_Diem_Moi_Hong_Gom_Toc"
   ```
2. Biên dịch bản chốt và chạy kết xuất MP4 Full HD `1080x1920 @ 30fps`:
   ```powershell
   python "D:\Antigravity\reel-video-skills\04-vohang-reel-studio\scripts\compile_reel_huong_b.py" --storyboard "<project>\storyboard.json"
   Set-Location "<project>\hf_build"
   npx --yes hyperframes render --quality looks --output "<Ten-Video>.mp4"
   Copy-Item "<Ten-Video>.mp4" "D:\Antigravity\reel-video-skills\output\CHOT-<Ten-Video>.mp4" -Force
   ```

### Bước 4: Bàn giao, Ghi Nhật Ký & Hỏi Đẩy Lên Drive
1. Ghi lịch sử vào `D:\Antigravity\reel-video-skills\CHANGES.log`.
2. Gửi đường dẫn bấm mở trực tiếp tới `D:\Antigravity\reel-video-skills\output\CHOT-<Ten-Video>.mp4` kèm file phụ đề `phu-de.srt`.
3. Hỏi Võ Hằng có cần tải bản chốt lên `skill-video-vohang/02_Video_Thanh_Pham/` trên Google Drive để tải về điện thoại đăng bài không.

---

## Khi Chạy Qua Telebot / Telegram (`@vohang_telegravity_bot` & `@vohang_cloud_bot`)

Khi người dùng nhắn tin qua cổng Telegram (`TeleGravity` - nhận biết qua workspace `Personal_Assistant` hoặc tệp đính kèm trong `inbox/`):
1. **Tiếp nhận đầu vào linh hoạt 3 nguồn:**
   - **Nguồn 1 (Đính kèm trực tiếp trong chat Telegram):** Lấy ngay video/file trong thư mục `inbox/` vừa gửi kèm tin nhắn.
   - **Nguồn 2 (Kho Drive mới):** Kiểm tra `skill-video-vohang/01_Video_Tho/` (qua `gdrive readonly ls 1lydHBI9vGcUnGuaOIl7-nsMK2ws8Duki` trên PC hoặc `rclone lsjson gdrive:skill-video-vohang/01_Video_Tho` trên VPS).
   - **Nguồn 3 (Dự phòng Drive TeleGravity khi chỉ đọc):** Nếu người dùng báo vừa tải lên Drive mà `01_Video_Tho/` trống, tự động kiểm tra tiếp `gdrive:TeleGravity/Video_Tho` (chỉ đọc tải về xử lý, tuyệt đối không sửa/xóa cấu trúc `TeleGravity/`).
2. **Gửi Cổng duyệt Storyboard `9:16` trực tiếp về màn hình điện thoại Telegram:**
   - Vì trên điện thoại không có khung Artifact bên cạnh như App máy tính, sau khi chạy `render_storyboard_preview.py`, hãy liệt kê tóm tắt từng cảnh (cỡ mặt `speaker_layout` + phụ đề in đậm từ khóa vàng) trong nội dung tin nhắn, **và gắn thẻ `[[SEND_FILE:/đường/dẫn/tuyệt/đối/scene_01.jpg]]`** (tối đa 6-8 ảnh `.jpg` từ `frame_jpegs`) ở các dòng cuối cùng của câu trả lời để Bot bắn thẳng ảnh chụp nguyên khung `9:16` vào khung chat Telegram cho Võ Hằng xem duyệt.
3. **Trên VPS Linux (`@vohang_cloud_bot`):**
   - Thư mục gốc Skill đặt tại `~/Projects/reel-video-skills/04-vohang-reel-studio`.
   - Mặc định dùng bộ lọc `01_Moc_Sang_Am_Nhanh` (`.cube` LUT bằng FFmpeg ~3s) để tối ưu CPU/RAM của VPS, và khi gọi `npx hyperframes render` thêm cờ `--concurrency 2` để tránh tràn RAM trên máy chủ nhỏ.
   - Với video hướng dẫn công cụ gửi vào VPS: ưu tiên ghép file video người dùng tự quay màn hình thô (`screen_video`); nếu cần máy tự mở trình duyệt cá nhân đã đăng nhập sẵn trên PC ở nhà thì nhắc người dùng nhắn sang `@vohang_telegravity_bot` (Bot Máy Nhà).
4. **Bàn giao Video MP4 về Telegram:**
   - Sau khi Võ Hằng nhắn duyệt và kết xuất xong MP4: nếu dung lượng file `< 48 MB`, gắn thẻ `[[SEND_FILE:/đường/dẫn/tuyệt/đối/CHOT-<Ten-Video>.mp4]]` và `[[SEND_FILE:/đường/dẫn/tuyệt/đối/phu-de.srt]]` ở cuối tin nhắn để gửi thẳng video chốt về điện thoại, đồng thời hỏi xem có cần sao lưu thêm lên `skill-video-vohang/02_Video_Thanh_Pham/` không (nếu file `>= 48 MB` thì tự tải lên `skill-video-vohang/02_Video_Thanh_Pham/` và gửi link Drive).

---

## Khi Võ Hằng Bổ Sung Thêm Filter / Nhạc / Icon / B-roll Mới Vào Kho Drive
Mỗi khi Võ Hằng thả thêm file cá nhân mới vào `skill-video-vohang/03_Kho_Nguyen_Lieu/` (ví dụ thêm file `.cube` mới vào `00_Filter_Lam_Dep/` hoặc clip quay bàn làm việc vào `00_Broll_Ca_Nhan/`), chỉ cần chạy lệnh quét cập nhật lại mục lục:

```powershell
python "D:\Antigravity\reel-video-skills\04-vohang-reel-studio\scripts\clone_and_sync_drive.py" --rescan
```
