# 04 · Võ Hằng Video Studio (`vohang-reel-studio`)

Xưởng sản xuất video **Dọc `9:16` (`1080x1920 @ 30fps`)** chuẩn Facebook Reels và **Ngang `16:9` (`1920x1080 @ 30fps`)** tối giản cho **Võ Hằng · Mẹ Xanh Lá** theo **Phương án A Đơn Sắc** (`Linen #F5F0E6` + duy nhất `Xanh Đại Lâm #1B4332`).

- **Kho GitHub chính thức:** `VoHangH4/reel-video-skills` (`https://github.com/VoHangH4/reel-video-skills`)

---

## Các Nâng Cấp Mới Nhất Đã Đóng Gói
1. **Bố cục Tối Giản Phương Án A (`compile_reel_minimal_a.py`):** Nền Linen phẳng `#F5F0E6` (0 lưới grid, 0 thanh trình duyệt giả 3 chấm, 0 viền/nhãn vàng chói), duy nhất 1 màu nhấn `Xanh Đại Lâm #1B4332`, **Vùng Vàng An Toàn Kép (`y = 286..1420`, `x = 60..940`)** chống cắt đầu/đuôi khi lướt Facebook News Feed (`4:5`) và chống che khi bấm xem Reels toàn màn hình, kết hợp **Zoom mượt kiểu Screen Studio** vào từng nút bấm.
2. **Ghép Chính Giọng Ghi Âm Của Võ Hằng (`prep_user_voice.py`):** Nhận trực tiếp file `.m4a / .mp3 / .wav / .ogg`, tự lọc ồn nền, chuẩn hóa `-16 LUFS` (`48kHz`) và căn mốc từng câu bằng Whisper.
3. **Âm thanh Tối Giản cho Video Hướng Dẫn Reels:** `0%` nhạc nền (BGM), giữ trọn giọng thật sạch + tiếng click/tick mảnh đúng nhịp bấm nút + tiếng chuông nhẹ ở màn chân ký cuối.
4. **Nhận diện Cố Định (Không Slogan):** Chỉ dùng **Logo 1 tròn** (`resources/brand/vohang-logo-circle.png`) + màn kết chân ký động **`VÕ HẰNG · MẸ XANH LÁ`**.
5. **Quy trình Chuẩn Phụ Nữ Mới Học AI Cơ Bản & Tự Động Tối Đa:** Bắt buộc **Test Thật trên nền tảng thực tế** (ưu tiên Google Gemini -> Apps Script thật, 0 lỗi đỏ) trước khi ra kịch bản ngắn chuẩn Reels (`190 - 230 từ`, `65 - 80s`), tự chạy liền mạch và chỉ dừng báo khi có điểm nghi ngờ.

---

## Cách Kéo Về Dùng Trên Máy Tính Ở Nhà (1 Phút)

### Nếu máy ở nhà CHƯA có thư mục này (Tải lần đầu):
```powershell
git clone https://github.com/VoHangH4/reel-video-skills.git
```

### Nếu máy ở nhà ĐÃ có thư mục này (Cập nhật bản mới nhất):
```powershell
Set-Location "<duong-dan-toi-reel-video-skills>"
git pull origin master
```

### Cài đặt Skill cho Antigravity trên máy ở nhà:
1. Mở thư mục `reel-video-skills` trong Antigravity.
2. Chép file `04-vohang-reel-studio\SKILL.md` (hoặc tạo file trỏ về `04-vohang-reel-studio\SKILL.md`) vào `C:\Users\<TenMay>\.gemini\config\skills\vohang-reel-studio\SKILL.md`.
3. Kiểm tra toàn bộ hệ thống chạy chuẩn bằng 1 lệnh:
   ```powershell
   python "04-vohang-reel-studio\tests\test_studio_pipeline.py"
   ```
