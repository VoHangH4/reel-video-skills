# Đặc Tả Thiết Kế Hệ Thống `skill-video-vohang` (`04-vohang-reel-studio`)

- **Ngày lập:** `2026-12-05`
- **Chủ sở hữu:** Võ Hằng (`Võ Hằng · Mẹ Xanh Lá` · `#vohangmexanhla`)
- **Kho lưu trữ GitHub:** `https://github.com/VoHangH4/reel-video-skills.git`
- **Kho Google Drive độc lập:** `skill-video-vohang/` (tài khoản `voh288256@gmail.com`, tách biệt hoàn toàn với `TeleGravity/`)

---

## 1. Mục Tiêu & Phạm Vi Hệ Thống

Xây dựng hệ thống sản xuất video dọc `9:16` (`1080x1920`, `30 fps`, H.264 + AAC `48 kHz`) tự động hóa cao, đồng nhất bộ nhận diện thương hiệu **Hướng B · Nắng Sớm Xuyên Tán Lá (Đại Lâm Mộc)** và tối ưu hóa 70% đến 80% chi phí token suy luận nhờ chuyển các tác vụ lặp lại sang kịch bản Python cục bộ.

### Trong phạm vi (In-Scope)
1. **Đóng gói Skill mới `04-vohang-reel-studio/`** trong kho `reel-video-skills` phục vụ 2 chế độ Reel có mặt thật của Võ Hằng:
   - **Chế độ 1 (`storytelling_reel`):** Kể chuyện / chia sẻ góc nhìn đúc kết thực tế kết hợp thẻ thông tin nổi (`floating cards`), sticker động Lottie và cảnh quay B-roll.
   - **Chế độ 2 (`tool_walkthrough_pip`):** Hướng dẫn công cụ trực quan (ChatGPT, Notion, Excel...) theo bố cục **Phương án B cân đối (`1080x1920`)**: khung trình duyệt thao tác lớn `992x1054px` ở trung tâm (có thanh tiến trình 3 bước, camera zoom chống cắt lề, con trỏ bấm + sóng click, gõ chữ trực tiếp, thanh công thức `formula_overlay`), khung người nói thu gọn sắc nét ở góc trái `248x326px`, hộp phụ đề ngang bên phải và dải chân trang thương hiệu ở đáy.
2. **Thiết lập Kho Google Drive độc lập `skill-video-vohang/`** thuộc quyền sở hữu 100% của Võ Hằng, sao chép đám mây toàn bộ `723` tài nguyên từ kho tham chiếu `Brand A` sang cấu trúc riêng, đồng thời bổ sung ngăn `00_Filter_Lam_Dep/` và `00_Broll_Ca_Nhan/`.
3. **Cổng duyệt `Bảng Storyboard Khung Hình Ghép Thực Tế (9:16)` trước khi kết xuất MP4:** Tự động nhận diện giọng nói, cắt nháp câu nói vấp theo khoảng lặng, biên dịch nháp HyperFrames (`0.1s`) và chụp nguyên khung dọc `1080x1920` đã ghép hoàn chỉnh của từng phân cảnh (`npx hyperframes snapshot` ~`6s`) mở cạnh khung chat. Nhờ đó Võ Hằng nhìn thấy chính xác cỡ mặt (`speaker_layout`: `hero` lớn giữa, `pip_left` nhỏ góc trái, `bottom_card` nửa dưới, `hidden` ẩn nhường B-roll), chữ tiêu đề, phụ đề tô vàng `#FDE047` và màn hình thao tác thật trước khi render MP4.
4. **Cơ chế lấy Thao tác Màn hình Thật Trực Tiếp Trên Máy (Không vẽ giao diện giả tạm):**
   - **Cơ chế mặc định (Live Authenticated Browser Capture cập nhật mới nhất tại thời điểm thực tế):** Khi Võ Hằng đã đăng nhập sẵn tài khoản trên trình duyệt của Antigravity (ChatGPT, Notion, Canva, Google Sheets, AI Studio...), Subagent `browser` tự mở trực tiếp giao diện thực tế mới nhất của nền tảng ngay tại thời điểm dựng bài, thực hiện đúng chuỗi thao tác theo lời Võ Hằng nói, đo tọa độ con trỏ `%`, tự che mờ vùng thông tin cá nhân (`blur_regions`) và chụp/ghi lại chuỗi màn hình thật đưa vào khung hướng dẫn.
   - **Dự phòng cho phần mềm cài cứng ngoài trình duyệt:** Vẫn nhận được file quay màn hình `screen_video` nếu người dùng đính kèm (ví dụ phần mềm kế toán 1C trên Windows).
5. **Nâng cấp lệnh tắt toàn cục `Video:` (`vohang-video-drive`)** trỏ thẳng về `04-vohang-reel-studio` và đồng bộ bảng màu Hướng B sang cấu hình của `minhdo-tutorial-video-factory` (cho các video ngang `16:9` vẽ tay bảng sáng).
6. **Lưu vết lịch sử đầy đủ trên GitHub:** Cập nhật `CHANGES.log` và đẩy mã nguồn, hồ sơ thương hiệu, tài liệu thiết kế, kế hoạch triển khai và bộ Skill lên `VoHangH4/reel-video-skills` theo từng chặng rõ ràng (loại trừ toàn bộ file `.mp4`, `.wav`, `output/` nặng qua `.gitignore`).

### Ngoài phạm vi (Out-of-Scope)
- Không cài đặt chồng bộ Remotion ~15 GB của `video-edit-plugin` lên máy.
- Không viết lại 2 skill Remotion cũ (`02-daily-english-flashcard-video`, `03-motivational-quote-video`) trong đợt này.
- Không đụng chạm vào thư mục `TeleGravity/` trên Google Drive (vốn phục vụ riêng cho hệ thống Telebot).

---

## 2. Kiến Trúc Kho Google Drive Độc Lập (`skill-video-vohang/`)

Thư mục gốc `skill-video-vohang/` nằm ngay tại cấp gốc (Root) trên Google Drive `voh288256@gmail.com`:

```text
skill-video-vohang/
├── 01_Video_Tho/                   # Nơi thả video quay điện thoại từ xa (tùy chọn bên cạnh ổ D / kéo thả chat)
├── 02_Video_Thanh_Pham/            # Nơi đẩy bản MP4 chốt + file .srt khi người dùng xác nhận cần tải về điện thoại
└── 03_Kho_Nguyen_Lieu/             # Kho tài nguyên cá nhân hóa (chủ sở hữu: voh288256@gmail.com)
    ├── 00_Filter_Lam_Dep/          # Chứa file màu 3D LUT (.cube) và cấu hình trang điểm AI (.json)
    │   ├── 01_Moc_Sang_Am_Nhanh.json
    │   ├── 02_Trang_Diem_Moi_Hong_Gom_Toc.json
    │   ├── 03_Ro_Net_Cong_So.json
    │   └── Warm_Morning_Linen.cube
    ├── 00_Broll_Ca_Nhan/           # Nơi Võ Hằng thả clip tự quay bàn làm việc, sổ tay, Notion, cây xanh
    ├── 01_Am_Thanh_SFX/            # Sao chép 12 nhóm (94 file) từ Brand A
    ├── 02_Nhac_Nen/                # Sao chép 22 nhóm (72 bài không lời) từ Brand A
    ├── 03_Hieu_Ung_Va_Lottie/      # Sao chép 59 Sticker động Lottie (.json/.lottie) + 31 overlay
    ├── 04_Chuyen_Canh/             # Sao chép 23 hiệu ứng chuyển cảnh
    └── 05_Broll_Da_Nganh/          # Sao chép 100 clip chung + 285 clip dọc theo 28 ngành
```

### Cơ chế Đồng bộ & Bộ nhớ đệm (`On-Demand Fetch + Cache`)
- Sao chép từ kho `Brand A` sang `03_Kho_Nguyen_Lieu/` thực hiện hoàn toàn trên máy chủ Google qua lệnh `gdrive mutate cp <SOURCE_ID> "<Ten_File>" --parent <DEST_FOLDER_ID>`, không tiêu tốn băng thông tải lên/xuống hay dung lượng ổ cứng máy tính.
- File mục lục cục bộ `04-vohang-reel-studio/resources/drive_catalog.json` lưu danh sách tài nguyên nhẹ gồm: `id` (Drive File ID mới trên Drive của Võ Hằng), `category`, `group`, `name`, `duration_sec`, `size_mb`, `md5`, `path`.
- Thư mục đệm cục bộ `D:\Antigravity\reel-video-skills\output\_drive_cache\<file_id>_<safe_name>` lưu các tài nguyên đã từng sử dụng. Trước khi tải một `id`, kịch bản kiểm tra `_drive_cache/`: nếu đã có sẵn và khớp kích thước thì tái sử dụng ngay lập tức (`0` giây tải mạng).

---

## 3. Cấu Trúc Thư Mục Skill `04-vohang-reel-studio/`

```text
04-vohang-reel-studio/
├── SKILL.md                            # Quy trình điều phối 4 bước tiết kiệm token cho Agent
├── README.md                           # Hướng dẫn sử dụng nhanh bằng tiếng Việt cho Võ Hằng
├── resources/
│   ├── brand_kit.json                  # Mã hóa máy đọc từ BRAND_KIT_VO_HANG.md (10 mã màu Hướng B, font, tỷ lệ)
│   ├── drive_config.json               # Lưu Folder ID của skill-video-vohang và các thư mục con trên Drive
│   ├── drive_catalog.json              # Chỉ mục nhẹ của toàn bộ file trong 03_Kho_Nguyen_Lieu/
│   └── filters/                        # Bản sao mặc định 3 preset làm đẹp + Warm_Morning_Linen.cube
└── scripts/
    ├── clone_and_sync_drive.py         # Khởi tạo cây skill-video-vohang, chép đám mây 723 file & quét cập nhật MD5
    ├── query_catalog.py                # Tìm nhanh SFX/Nhạc/Lottie/B-roll/Filter theo từ khóa, chỉ in top N dòng
    ├── auto_draft_storyboard.py        # Chạy Whisper trên bản gốc, lọc câu lặp/khoảng lặng, xuất ảnh mặt thật & bản nháp Markdown
    ├── process_speaker_video.py        # Cắt nối CFR 30fps, khử ồn giọng -16 LUFS, áp LUT .cube hoặc Trang điểm/Gom tóc AI
    ├── fetch_drive_assets.py           # Tải đúng các Drive File ID có trong storyboard.json về _drive_cache/
    └── compile_reel_huong_b.py         # Biên dịch storyboard.json -> dự án HyperFrames (HTML + GSAP + phu-de.srt)
```

---

## 4. Schema Dữ Liệu Giao Tiếp Giữa Các Bước (`storyboard.json`)

Để AI không bao giờ phải viết lại hàng trăm dòng HTML/CSS cho từng video, mọi dự án con tại `output/<YYYYMMDD-slug>/storyboard.json` tuân thủ schema gọn nhẹ sau:

```json
{
  "meta": {
    "slug": "20261205-tao-anh-chatgpt",
    "mode": "tool_walkthrough_pip",
    "ratio": "9:16",
    "title": "3 Bước Tạo Ảnh Mộc Tự Nhiên Trên ChatGPT",
    "raw_video": "D:/Antigravity/reel-video-skills/output/chatgpttaoanh.mp4",
    "filter_preset": "01_Moc_Sang_Am_Nhanh",
    "bgm_drive_id": "<DRIVE_FILE_ID_HOAC_AUTO_COZY_PIANO>",
    "bgm_volume_db": -22
  },
  "keep_segments": [
    { "seg_id": "s1", "raw_start": 5.52, "raw_end": 13.08, "transcript": "Nhiều chị em nhờ ChatGPT vẽ ảnh đăng bài..." }
  ],
  "scenes": [
    {
      "id": "sc1",
      "start": 0.0,
      "end": 7.56,
      "speaker_layout": "pip_left",
      "step_index": 0,
      "step_badge": "MỞ ĐẦU",
      "header_sans": "Tạo ảnh trên ChatGPT",
      "header_hand": "sao nhìn cứ bóng bẩy giả giả?",
      "visual_type": "screen_spotlight",
      "visual_payload": {
        "url": "https://chatgpt.com",
        "image": "screens/01_problem.png",
        "screen_video": "",
        "video_trim_start": 0.0,
        "zoom": { "scale": 1.12, "origin": "62% 54%", "at_sec": 2.95 },
        "highlight_box": { "left": 244, "top": 216, "width": 668, "height": 560, "style": "warn" },
        "callout": { "tag": "NGUYÊN NHÂN", "heading": "Mặt bàn bóng loáng", "body": "Câu lệnh thiếu chất liệu thật", "pos": "bottom-left" }
      },
      "sfx": [{ "at_sec": 3.05, "drive_id": "<ID_HOAC_LOCAL_NAME>", "volume": 0.22 }]
    }
  ],
  "subtitles": [
    { "start": 0.08, "end": 2.92, "pre": "Nhiều chị em nhờ ", "kw": "ChatGPT vẽ ảnh", "post": " đăng bài" }
  ]
}
```

Các loại `visual_type` được `compile_reel_huong_b.py` hỗ trợ sẵn không cần viết thêm CSS:
1. `hero_talking` (Dành cho `storytelling_reel`: người nói khung lớn kết hợp tiêu đề 2 tầng và sticker Lottie).
2. `floating_cards` (Dành cho `storytelling_reel`: người nói nửa dưới + 1 đến 3 thẻ giấy kem nổi nửa trên).
3. `broll_showcase` (Phát clip B-roll từ kho Drive kèm nhãn ghi chú viết tay).
4. `split_comparison` (Đối chiếu Trước & Sau trực quan kèm nhãn ghim chi tiết).
5. `screen_spotlight` (Ảnh chụp giao diện hoặc khung DOM thao tác thật có camera zoom, `hl-box`, `callout-card`, con trỏ click + sóng, hoặc chuyển `before -> after`).
6. `live_prompt_typing` (Gõ trực tiếp từng ký tự vào ô nhập công cụ đồng bộ theo thời gian thực + thanh công thức `formula_overlay` 3 cột ở đáy).
7. `outro_recap` (Thẻ tổng kết 3 bước kèm ảnh thành phẩm để khán giả chụp màn hình lưu lại).

---

## 5. Quy Trình Vận Hành 4 Nhịp & 6 Chốt Chặn Tiết Kiệm Token

```mermaid
flowchart LR
    A["1. Lệnh Video: + Clip thô"] --> B["2. auto_draft_storyboard.py\n(0 token: Whisper + Cắt vấp + Ảnh thật)"]
    B --> C["CỔNG DUYỆT DUY NHẤT\nBảng Storyboard Markdown có ảnh thật"]
    C -->|"Võ Hằng duyệt / chỉnh chữ"| D["3. fetch_drive_assets + process_speaker\n+ compile_reel_huong_b.py"]
    D --> E["4. Kiểm định 1 tấm contact-sheet\n-> Render MP4 + .srt -> Hỏi đẩy Drive"]
```

1. **Nhịp 1 (Tiếp nhận linh hoạt):** Người dùng nhắn `Video: <yêu cầu>`. Nếu file nằm ở `skill-video-vohang/01_Video_Tho/` trên Drive, tải file thô đó về `output/<slug>/raw/`.
2. **Nhịp 2 (Dựng Bảng Storyboard tự động):**
   - Chạy `auto_draft_storyboard.py` trên bản gốc: trích âm thanh `16kHz` qua module `wave` chuẩn (tránh lỗi PyAV trên Windows), nhận diện `word_timestamps` bằng `faster-whisper`, gom câu theo khoảng nghỉ `>= 0.45s`, đánh dấu các câu bị nói lặp liên tiếp, và trích 1 ảnh JPEG nhỏ (`360px`) tại giữa mỗi câu giữ lại.
   - Chạy `query_catalog.py` lấy top 3–5 gợi ý Nhạc nền / SFX / Lottie / B-roll khớp chủ đề.
   - Ghi Bảng Storyboard (có nhúng ảnh chụp mặt thật từng đoạn + câu giữ / câu cắt + từ khóa tô vàng `#FDE047` + Filter mặc định `01_Moc_Sang_Am_Nhanh`) ra Artifact mở cạnh khung chat và **DỪNG CHỜ DUYỆT**.
3. **Nhịp 3 (Xử lý hậu kỳ & Biên dịch không tốn token):**
   - Ngay khi người dùng xác nhận duyệt (hoặc yêu cầu sửa chữ / đổi sang Filter `02_Trang_Diem_Moi_Hong_Gom_Toc`), cập nhật `storyboard.json`.
   - Chạy `fetch_drive_assets.py` kéo đúng các file chưa có trong `_drive_cache/`.
   - Chạy `process_speaker_video.py`: cắt nối chính xác theo mốc gốc rồi quy đổi thời gian phụ đề (không chạy lại Whisper trên bản cắt), lọc ồn giọng nói về `-16 LUFS`, áp Filter `.cube` (3 giây) hoặc chạy MediaPipe `static_image_mode=True` tuần tự nếu chọn Filter trang điểm AI.
   - Chạy `compile_reel_huong_b.py` sinh toàn bộ `index.html`, `hyperframes.json` và `phu-de.srt` (kiểm tra tự động cấm ký tự em-dash `U+2014` và chuẩn hóa dấu `·` cho font `Mali`).
4. **Nhịp 4 (Kiểm định lưới & Kết xuất cuối):**
   - Chạy `npx hyperframes snapshot` xuất **1 tấm `contact-sheet.jpg` duy nhất** để kiểm tra nhanh không tràn lề, không che mặt.
   - Chạy `npx hyperframes render --quality looks` xuất MP4 Full HD ra `output/<slug>/` và chép bản chốt ra `output/CHOT-<Ten>.mp4`.
   - Ghi lịch sử vào `CHANGES.log` và hỏi người dùng trước khi tải bản chốt lên `skill-video-vohang/02_Video_Thanh_Pham/` hoặc commit cập nhật mã nguồn lên GitHub.

---

## 6. Xử Lý Lỗi, An Toàn & Kiểm Thử Xác Minh

- **An toàn dữ liệu:** Không bao giờ tự ý xóa bất kỳ file nào trên ổ cứng hoặc trên Google Drive `skill-video-vohang/` khi chưa hỏi ý kiến Võ Hằng.
- **Tương thích Windows thực tế (đã kiểm chứng):**
  - Mọi lệnh PowerShell tự làm mới biến `PATH` cho `uv`, `node`, `ffmpeg`, `gdrive`.
  - Xử lý trang điểm AI dùng tiến trình đơn `static_image_mode=True` trên Python 3.11 + `mediapipe<0.10.22` để không bao giờ treo TFLite XNNPACK trên Windows.
  - Sao chép đám mây `723` file có cơ chế lưu trạng thái tiếp tục (`resume state JSON`): nếu mạng chập chờn giữa chừng, chạy lại kịch bản sẽ tự bỏ qua các file đã chép xong, không bao giờ chép trùng 2 bản.
- **Tiêu chí nghiệm thu hệ thống:**
  1. Cây thư mục `skill-video-vohang/` trên Google Drive có đủ 3 nhánh và chép thành công kho tài nguyên + 3 preset Filter ban đầu; `drive_catalog.json` tra cứu hoạt động dưới `0.2 giây`.
  2. Chạy thử trọn luồng `auto_draft_storyboard.py` -> `compile_reel_huong_b.py` -> `hyperframes check` đạt `0` lỗi lint nghiêm trọng và `0` lỗi âm thanh.
  3. Kho GitHub `VoHangH4/reel-video-skills` lưu đầy đủ `BRAND_KIT_VO_HANG.md`, `CHANGES.log`, tài liệu thiết kế, kế hoạch triển khai và mã nguồn `04-vohang-reel-studio/` (dung lượng repo gọn nhẹ, không dính file `.mp4`/`.wav`).
