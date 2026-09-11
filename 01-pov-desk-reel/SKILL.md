---
name: pov-desk-reel
description: >
  Quy trình sản xuất video ngắn POV Bàn làm việc & Màn hình số (Notion + AI Agent) chuẩn Reels/TikTok/Shorts cho Võ Hằng.
  Tự động hóa 100%: Cắt ghép video theo từng câu nói của giọng đọc thật, khử sạch tạp âm môi trường/micro,
  lồng nhạc nền không lời chuẩn Cozy Neo-Classical Piano / Cottagecore (Free không bản quyền theo phong cách Anne of Green Gables: Rainy Window),
  gắn Hook Badge nổi bật, captions động và watermark thương hiệu 'Võ Hằng • Mẹ Xanh Lá'.
version: 1.0.0
status: approved
zone: B
keywords: [pov-reel, desk-setup, notion-tips, video-automation, ffmpeg, audio-denoise, cozy-piano, copyright-free-music, mother-green-leaf]
created: 2026-09-11
---

# Skill: POV Desk Reel Creator (Sản Xuất Video Ngắn Bàn Làm Việc & Notion)

> **Triết lý sản xuất:** "Không dùng hoạt hình ảo hay quay màn hình vô hồn. Khán giả ở lại vì bàn làm việc thật, bàn phím cơ, chậu cây xanh, ngón tay tương tác thật và một giọng nói ấm áp, bình an."

---

## 1. BẢN GHI NHỚ GU ÂM NHẠC CHUẨN VÕ HẰNG (BẮT BUỘC)

### DNA Âm Nhạc Cốt Lõi
* **Hình mẫu tham chiếu (Ground Truth):** Track *Hills in the Rain* (phút 22:39–24:44) trong tuyển tập `Anne of Green Gables: rainy window (a playlist)`.
* **Thể loại:** **Cozy Neo-Classical Piano / Warm Acoustic Cottagecore** (Nhạc thính phòng mộc, chữa lành, không lời).
* **Đặc tính âm thanh:**
  * **Nhạc cụ chính:** Tiếng đàn Piano mộc trong trẻo, nốt rơi chậm rãi, tròn trịa, kết hợp tiếng vĩ cầm trầm (Cello/Strings) hoặc acoustic guitar rải nhẹ.
  * **Nhịp điệu (Tempo):** Chậm rãi, thư thái (khoảng 60 – 72 BPM).
  * **Lệnh cấm tuyệt đối:** 
    * KHÔNG dùng nhạc có lời (vocal).
    * KHÔNG dùng nhạc EDM, remix, trap beat điện tử dồn dập hoặc tiếng gõ ồn ào.
    * KHÔNG dùng nhạc bi lụy, u ám.
  * **Quy tắc bản quyền:** BẮT BUỘC dùng nhạc **100% Miễn phí Bản quyền (Royalty-Free / Public Domain / CC0 / YouTube Audio Library)** cho phép sử dụng thương mại trên mọi nền tảng không bị gậy bản quyền hay tắt tiếng.
  * **Kỹ thuật hòa âm (Audio Mixing):**
    * Giọng nói của Hằng: Chuẩn hóa âm lượng `-16 LUFS`, lọc sạch tạp âm (`afftdn` + `highpass/lowpass`).
    * Nhạc nền: Đánh ngầm ở mức `-22dB` đến `-24dB`, ducking tự động né tiếng dưới giọng nói, fade in 0.5s ở đầu và fade out 1.5s ở cuối.

---

## 2. BỘ NHẬN DIỆN THỊ GIÁC BẤT BIẾN (BRAND IDENTITY)

1. **Bối cảnh quay (Mise-en-scène):**
   * Góc máy POV chếch 45 độ từ trên ngực/vai nhìn xuống bàn làm việc.
   * Khung hình bắt buộc thấy: Mép bàn phím cơ + Chậu cây trầu bà xanh mát + Màn hình máy tính.
   * Tương tác bằng ngón tay thật (chạm tab, chỉ cột, gõ ô lỗi, xòe tay, lướt ngang).
2. **Hook Badge (0 – 3.5s đầu):**
   * Khung nổi bật ở giữa màn hình (Pill Badge) giữ chân người lướt feed.
   * Màu nền: Xanh lá rừng đậm (`#274D3D@0.95`) hoặc Đỏ gạch (`#8B0000@0.9`).
   * Chữ: Trắng in hoa, font Segoe UI Bold / Arial Bold, căn giữa sắc nét.
3. **Phụ đề & Typography:**
   * Font chữ hệ thống không lỗi dấu tiếng Việt (Segoe UI Bold / Arial Bold).
   * Kỹ thuật chống lỗi font: **Bắt buộc tách riêng từng dòng text độc lập, không dùng `\r\n`** để triệt tiêu hoàn toàn lỗi ký tự ô vuông `▯`.
4. **Watermark Thương Hiệu (Góc trên bên phải):**
   * Dòng chữ nhỏ tinh tế: `Võ Hằng • Mẹ Xanh Lá` (font 14px, nền bán trong suốt `0x1E1E1E@0.65`).

---

## 3. QUY TRÌNH SẢN XUẤT 4 BƯỚC SIÊU TỐC (SOP)

```
[Bước 1: Quay video POV] ──> [Bước 2: Thu âm Voiceover] ──> [Bước 3: Chạy Pipeline AI] ──> [Bước 4: Xuất bản 30s]
  (25-35s ngón tay chỉ)        (Ghi âm bằng điện thoại)        (Khử ồn + Cắt + Mix BGM)       (Reel_Notion_Done.mp4)
```

### Bước 1: Chuẩn bị Video gốc
* Cầm điện thoại quay lại màn hình máy tính thực tế (25 – 35 giây).
* Dùng ngón tay chạm/chỉ trực tiếp vào các phần Notion:
  * Nhịp 1: Lướt menu cồng kềnh.
  * Nhịp 2: Chạm các tab view, lướt qua các cột màu mè.
  * Nhịp 3: Gõ 2 nhịp vào ô lỗi/bảo trì.
  * Nhịp 4: Lia qua phần 2 cột tối giản hoặc không gian cây xanh bình an.

### Bước 2: Chuẩn bị Giọng đọc (Voiceover)
* Mở app Ghi âm trên iPhone/Android, đọc kịch bản theo nhịp tự nhiên (ấm áp, thong thả, chia sẻ thật lòng).
* Lưu file âm thanh (`.m4a`, `.mp3`, `.wav`) và thả vào thư mục `Reel/`.

### Bước 3: Thực thi Pipeline tự động (`build_videomau_reel.py`)
AI Agent tự động kích hoạt script thực hiện:
1. **Lọc tạp âm giọng nói:** Áp dụng `ffmpeg -af "highpass=f=80,lowpass=f=11000,afftdn=nr=16:nf=-25,loudnorm=I=-16:TP=-1.5:LRA=11"`.
2. **Bóc tách timeline:** Cắt các phân đoạn video khớp đúng từng câu nói của Voiceover.
3. **Chèn đồ họa:** Gắn Hook Badge, Captions gãy gọn và Watermark thương hiệu.
4. **Mix nhạc nền Cozy Piano:** Tự động loop nhạc nền không lời, ducking ngầm ở mức `-22dB` và fade out mượt mà.

### Bước 4: Kiểm duyệt chất lượng (QA Gate)
Video đạt chuẩn xuất bản khi:
* [x] Thời lượng từ 25 – 35 giây (khổ dọc 9:16).
* [x] Giọng nói trong trẻo, không tiếng ù gió hay tiếng quạt.
* [x] Nhạc nền Cozy Piano du dương, êm dịu, không tranh chấp giọng đọc.
* [x] Tuyệt đối không có lỗi hiển thị ô vuông `▯`.
* [x] Nhịp ngón tay chỉ ăn khớp hoàn hảo với câu nói trên màn hình.
