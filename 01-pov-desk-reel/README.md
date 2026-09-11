# POV Desk Reel Skill (Võ Hằng • Mẹ Xanh Lá)

Hệ thống đóng gói kỹ năng tự động hóa sản xuất video ngắn Reel/TikTok/Shorts chuẩn phong cách **POV Desk Screen-Pointing** dành riêng cho Võ Hằng.

---

## 1. Cấu Trúc Thư Mục Skill
```
pov-desk-reel/
├── SKILL.md                          ← Bản đặc tả kỹ năng và quy tắc sản xuất
├── README.md                         ← Hướng dẫn sử dụng nhanh
├── assets/
│   └── audio/
│       └── cozy_piano_bed.wav        ← Nhạc nền Cozy Piano mộc mạc không bản quyền
├── references/
│   └── music-curation.md             ← Bản ghi nhớ gu âm nhạc Anne of Green Gables
└── scripts/
    └── render_reel.py                ← Engine Python + FFmpeg tự động hóa render
```

---

## 2. Tiêu Chuẩn Âm Nhạc Bất Biến (Theo Yêu Cầu Võ Hằng)
* **Hình mẫu chuẩn:** [Anne of Green Gables: rainy window](https://www.youtube.com/watch?v=so9Z1OAoxuY&t=1414s) (Track: *Hills in the Rain*).
* **Gu âm nhạc:** Cozy Classical Piano / Cottagecore mộc mạc, thư thái, dịu dàng, nốt piano rơi chậm, không lời, không beat điện tử dồn dập.
* **100% Free Bản quyền:** Tự do kiếm tiền và sử dụng trên mọi nền tảng mạng xã hội.

---

## 3. Cách Sử Dụng
Mỗi khi có video mới:
1. Thả file video quay bàn làm việc vào thư mục `Reel/`.
2. Thả file ghi âm giọng đọc vào thư mục `Reel/`.
3. Nhắn AI Agent: *"Chạy skill pov-desk-reel cho video này"* -> AI sẽ tự động khử ồn, cắt ghép khớp từng câu nói, lồng nhạc Cozy Piano và xuất bản file MP4 hoàn chỉnh.
