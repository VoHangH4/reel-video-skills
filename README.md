# Reel Video Skills Vault (Bộ Sưu Tập Kỹ Năng Làm Video Reel)

> **Kho lưu trữ các Agent Skills chuẩn Google Antigravity chuyên biệt cho sản xuất video ngắn dạng dọc 9:16 (Facebook Reels, Instagram Reels, TikTok, YouTube Shorts) của Võ Hằng (Mẹ Xanh Lá).**

---

## 🌿 TRIẾT LÝ NỘI DUNG & ĐỊNH VỊ THƯƠNG HIỆU

* **Tác giả:** Võ Hằng • Mẹ Xanh Lá (Remote Setup Specialist / Digital Workspace Consultant).
* **Triết lý sản xuất:** "Không lạm dụng đồ họa hoạt hình ảo hay quay màn hình vô hồn. Người xem ở lại vì **bàn làm việc thật, bàn phím cơ, chậu cây xanh, ngón tay tương tác thật** và một giọng nói chân thành, ấm áp."
* **Gu âm nhạc bất biến:** **Cozy Neo-Classical Piano / Cottagecore Instrumental** (Hình mẫu track *Hills in the Rain* từ tuyển tập *Anne of Green Gables: rainy window*). 100% nhạc không lời, không bản quyền (Royalty-Free / CC0 / YouTube Audio Library), ducking ngầm `-22dB` dưới giọng nói.

---

## 📂 DANH MỤC CÁC KỸ NĂNG & HỒ SƠ THƯƠNG HIỆU

- **Hồ sơ Hệ màu & Bộ chữ Thương hiệu Đồng nhất (Web App · Facebook · Video):** [`BRAND_KIT_VO_HANG.md`](./BRAND_KIT_VO_HANG.md) *(Hướng B: Nắng Sớm Xuyên Tán Lá · Đại Lâm Mộc)*

| Thư mục | Tên Kỹ Năng | Ứng dụng thực tế | Công nghệ cốt lõi |
| :--- | :--- | :--- | :--- |
| [`01-pov-desk-reel/`](./01-pov-desk-reel/) | **POV Desk Reel Creator** | Quay bàn làm việc, chia sẻ mẹo Notion, dọn dẹp hệ thống số, quy trình AI kế toán | Python + FFmpeg audio denoise (`afftdn`) + Auto cut + Cozy Piano BGM |
| [`02-daily-english-flashcard-video/`](./02-daily-english-flashcard-video/) | **Daily English Flashcard Video** | Video từ vựng tiếng Anh 9:16 mỗi ngày 20s (phục vụ mục tiêu học tiếng Anh sáng) | Remotion Engine + Edge-TTS (US/UK) + Visual Card |
| [`03-motivational-quote-video/`](./03-motivational-quote-video/) | **Motivational Quote Video** | Video trích dẫn vĩ nhân, bài học nội tâm, câu nói truyền cảm hứng | Remotion Engine + Font Spectral tiếng Việt chuẩn + Vbee narration |
| [`04-vohang-reel-studio/`](./04-vohang-reel-studio/) | **Võ Hằng Reel Studio (Chuẩn Mới Khuyên Dùng)** | Kể chuyện chia sẻ + Hướng dẫn công cụ trực tiếp trên máy (`9:16`), đổi cỡ mặt linh hoạt, duyệt Storyboard khung ghép `1080x1920`, nối kho Google Drive `skill-video-vohang/` | HyperFrames (HTML+GSAP) + `faster-whisper` + 3D LUT `.cube` / AI Makeup + `gdrive` Cache |

---

## 🛠 HƯỚNG DẪN CÀI ĐẶT VÀO ANTIGRAVITY WORKSPACE

Để sử dụng bất kỳ skill nào trong bộ sưu tập này cho dự án Antigravity của bạn:

1. Sao chép thư mục skill mong muốn vào thư mục `.agents/skills/` của workspace:
   ```bash
   # Ví dụ: Kích hoạt skill POV Desk Reel
   cp -r 01-pov-desk-reel/ /path/to/workspace/.agents/skills/pov-desk-reel/
   ```

2. Trong khung chat Antigravity, chỉ cần gọi tên skill hoặc yêu cầu tự nhiên:
   * *"Chạy skill pov-desk-reel cho video này"*
   * *"Tạo video từ vựng tiếng Anh bằng daily-english-flashcard-video"*
   * *"Dựng video trích dẫn câu nói của James Clear bằng motivational-quote-video"*

---

## 📜 GIẤY PHÉP (LICENSE)
Toàn bộ mã nguồn và tài liệu trong kho lưu trữ này được phát hành theo giấy phép [MIT License](./LICENSE). Hoàn toàn mở, tự do sử dụng và tùy biến cho mục đích cá nhân và thương mại.
