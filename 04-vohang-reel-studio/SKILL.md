---
name: vohang-reel-studio
description: >
  Xưởng sản xuất video ngang 16:9 (1920x1080) khung hướng dẫn cỡ lớn và video dọc 9:16 (1080x1920) chuẩn Facebook Reels cho Võ Hằng · Mẹ Xanh Lá theo hệ màu Hướng B Đại Lâm Mộc.
  Hỗ trợ trọn vẹn 3 chế độ nguồn: (1) Giọng ghi âm thật của Võ Hằng ghép vào màn hình hướng dẫn (ra kịch bản -> Võ Hằng thu âm gửi file -> tự lọc ồn -16 LUFS & căn mốc từng câu bằng Whisper), (2) Video có mặt thật (4 chế độ speaker_layout + bộ lọc 3D LUT), và (3) Giọng AI nữ miền Bắc 100% thu nguyên mạch 1 lần.
  Khóa cứng bộ nhận diện 1 Logo tròn (Logo 1) góc trên-trái, màn kết chữ ký động VÕ HẰNG · MẸ XANH LÁ (không kèm slogan), cổng duyệt ảnh đầu ra trước khi xuất MP4 và đồng bộ GitHub sau mỗi phiên.
---

# Võ Hằng Video Studio (`04-vohang-reel-studio`)

Hệ thống dựng video **Ngang `16:9` (`1920x1080`, `30 fps`)** và **Dọc `9:16` (`1080x1920`, `30 fps`)** chuẩn H.264 + AAC `48 kHz` kèm phụ đề `.srt`, thiết kế riêng cho thương hiệu **`Võ Hằng · Mẹ Xanh Lá`** theo hệ màu **Hướng B · Nắng Sớm Xuyên Tán Lá**.

- **Thư mục gốc Skill:** `D:\Antigravity\reel-video-skills\04-vohang-reel-studio`
- **Sổ tay Đạo diễn Nghiêm khắc (BẮT BUỘC đọc trước khi lên phân cảnh):** `D:\Antigravity\reel-video-skills\04-vohang-reel-studio\references\director_playbook.md`
- **Hồ sơ màu & chữ bắt buộc:** `D:\Antigravity\reel-video-skills\BRAND_KIT_VO_HANG.md` và `resources/brand_kit.json` (đồng bộ trực tiếp hệ màu website `byvohang.com`: Giấy màu nước 300gsm loang xanh lá cực nhẹ `paper_watercolor_sage_wash.png` · Xanh rừng trầm `#1F3A2E` · Đất nung `#A84F2F` · Chữ viết tay `Mali` + `Be Vietnam Pro`)
- **Logo cố định (bản chính thức v2):** `resources/brand/vohang-logo-circle-v2.png` (Logo tròn minh họa chì màu áo xanh jean, bó hoa cúc tươi, má hồng đất nung, viền xanh rêu đậm; giữ bản cũ `vohang-logo-circle.png` để tương thích ngược Tập 1 - Tập 3)
- **Kho Google Drive độc lập (tách biệt hoàn toàn với `TeleGravity`):** `skill-video-vohang/` (`resources/drive_config.json`, `resources/drive_catalog.json`, bộ nhớ đệm `D:\Antigravity\reel-video-skills\output\_drive_cache\`)

---

## Quy Chuẩn Bắt Buộc (Khóa Cứng Cho Mọi Video Tiếp Theo)

1. **Nhận diện thương hiệu tinh gọn (Lành & Mộc · Đồng bộ 100% `byvohang.com` · Không Slogan):**
   - Dùng **Logo tròn mới** (`vohang-logo-circle-v2.png`) và tên **`Võ Hằng` (`Mali`) · `MẸ XANH LÁ` · `byvohang.com`**; tuyệt đối **không chèn slogan** (*"Gỡ việc cho người nhiều vai"*, *"Hệ thống số"*...) ở bất kỳ đâu trên video.
   - **LUẬT CỨNG TỐI GIẢN & TRIỆT YẾU TỐ AI:** Trong suốt các cảnh hướng dẫn thao tác, **KHÔNG gắn logo nhỏ ở góc trên, KHÔNG gắn thanh tiến độ (progress bar), KHÔNG dùng lưới nền phát sáng AI, KHÔNG dùng chữ nghiêng uốn lượn (`&`) hay hộp viên thuốc phát sáng**.
   - **Logo tròn mới + `Võ Hằng · MẸ XANH LÁ`** chỉ xuất hiện **1 lần duy nhất ở Màn kết bố cục ĐỨNG chuẩn `9:16`** (`brand_signature_outro` trên nền giấy màu nước 300gsm loang xanh lá cực nhẹ có khung viền tạp chí mảnh -> Logo tròn xuất hiện chính giữa tâm -> chữ viết tay `Võ Hằng` + `MẸ XANH LÁ` -> con trỏ bấm `LƯU VIDEO` chuyển sang nút Đất nung `#A84F2F` `ĐÃ LƯU` + rung chuông + `f` / `Zalo` + `byvohang.com`).
2. **Hệ Màu & Chất Liệu Chuẩn Đã Khóa (Giấy Vẽ Màu Nước 2 · `theme: "watercolor_paper"`):**
   - **Nền chính (tờ giấy thật, cắt chói 100%):** Giấy vẽ màu nước 300gsm hạt nổi thật loang xanh lá cực nhẹ ở 4 góc (`resources/backdrops/paper_watercolor_sage_wash.png`, sắc ngà dịu `#ECE6D9`).
   - **Chữ & điểm nhấn (`80% Be Vietnam Pro · 20% Viết tay Mali`):** Chữ tiêu đề chính `#1B2A22`, từ khóa `[[nhấn]]` dùng chữ viết tay `Mali Bold` màu `#1F4432` quẹt bút nhớ vàng nắng dịu (`rgba(242,206,114,0.56)`), chú thích phụ dùng `Mali` màu `#565D54`.
   - **Khung bảng tính & Vùng nhấn:** Ảnh chụp màn hình thật co **ôm sát đúng tỷ lệ ảnh thật** (0% khoảng trắng thừa trên-dưới) nổi bằng bóng mềm mảnh; vòng khoanh & gợn sóng con trỏ dùng đúng màu **Đất nung `#A84F2F`** của nút CTA trên `byvohang.com`.
   - **Thanh phụ đề bên dưới:** Nền **Xanh rừng trầm `#1F3A2E`** (đúng mã chân trang `byvohang.com`), chữ kem `#FAF8F4`, từ khóa vàng mật `#F5CF7E`, cắt ngắn 6 - 10 chữ/nhịp.
   - **Dọc `9:16` (`1080x1920`, ưu tiên cho Facebook Reels <= 85s):** Đặt toàn bộ nội dung quan trọng trong **Vùng Vàng An Toàn Kép** để không bị cắt trên News Feed (`4:5`) và không bị giao diện Reels (trên `220px`, dưới `450px`, phải `140px`) che mất.
   - **Ngang `16:9` (`1920x1080`, dùng cho YouTube dài / bài giảng xem máy tính):** Khung thao tác thật cỡ lớn `1780x904`, bỏ thanh trình duyệt giả và bỏ danh sách bước dài bên dưới.
   - **Luật 100% Ảnh Chụp Màn Hình Thật & Cổng Duyệt Bảng Ảnh Mở Toàn Bộ:** Mọi bước thao tác trên công cụ **bắt buộc dùng ảnh chụp màn hình thật khớp đúng tên hàm và cài đặt của bài hiện tại** (tuyệt đối không dùng lại ảnh bài cũ, không thay bằng thẻ hộp màu AI). Bắt buộc che mờ avatar/email cá nhân, cắt sạch sidebar chat cá nhân và **trình bảng dải ảnh mở toàn bộ (không ẩn trong carousel)** để Võ Hằng duyệt trước khi render MP4.
3. **Minh họa bước dùng AI (ChatGPT / Google Gemini):**
   - Khi hướng dẫn dán yêu cầu vào ChatGPT/Gemini, bắt buộc thể hiện và nói rõ **2 nhịp liên tiếp**: (A) dán câu yêu cầu bằng tiếng Việt vào ô chat -> bấm Gửi; (B) **kết quả ChatGPT trả ra là đoạn code / thành phẩm cụ thể** -> bấm nút `Sao chép mã (Copy)`.
4. **Quy chuẩn giọng đọc & Âm thanh tối giản (Ưu tiên giọng thật của Võ Hằng):**
   - **Chế độ ưu tiên (Giọng thật của Võ Hằng):** Ra kịch bản gọn từng bước để Võ Hằng tự ghi âm, sau đó chạy `scripts/prep_user_voice.py` để lọc ồn, chuẩn hóa `-16 LUFS` và căn mốc từng từ bằng Whisper.
   - **Âm thanh cho video hướng dẫn thao tác Reels (Chốt 09/12):** **Tắt hẳn nhạc nền (0% BGM)** xuyên suốt cả video và chân ký cuối để giữ 100% tập trung và nhịp nhanh chuẩn Reels. Chỉ giữ **giọng nói thật sạch (`-16 LUFS`) + các tiếng SFX mảnh thực tế đúng nhịp bấm** (`ui_click` / tick nhẹ khi con trỏ bấm nút và `soft_chime` mảnh lúc xoay Logo chân ký cuối). *(Nhạc piano không lời như Canon in D chỉ dùng cho video kể chuyện / chia sẻ tâm sự).*
   - **Chế độ dự phòng (Giọng AI Gemini TTS):** Bắt buộc thu **nguyên mạch 1 lần duy nhất** kèm chỉ dẫn `"Read aloud in a consistent standard Northern Vietnamese Hanoi female accent:\n"` để khóa **100% giọng nữ miền Bắc chuẩn Hà Nội**, tuyệt đối không thu rời từng cảnh gây đan xen giọng Bắc - Nam.
5. **Chế Độ Vận Hành Tự Động Tối Đa (Chỉ Dừng Báo Khi Có Điểm Nghi Ngờ):**
   - Tự chủ chạy liền mạch toàn bộ chuỗi việc (tự chọn công cụ phù hợp nhất như ưu tiên Google Gemini khi tài khoản Google đã đăng nhập sẵn, tự Test Thật, tự kiểm định `0` lỗi lint/audio, tự hậu kỳ giọng & ghép khung hình).
   - **Không hỏi lắt nhắt từng bước nhỏ.** Chỉ dừng lại báo Võ Hằng khi có **điểm nghi ngờ hoặc chốt chặn an toàn thực sự**:
     1. Gặp đăng nhập, CAPTCHA/xác minh con người hoặc hộp thoại cấp quyền tài khoản (`Xem lại quyền -> Cho phép`).
     2. Test Thật trên công cụ thực tế phát sinh lỗi hoặc kết quả không khớp kỳ vọng.
     3. File giọng ghi âm của Võ Hằng có đoạn đọc vấp lặp lại, tạp âm lớn, hoặc từ khóa Whisper phiên âm nghi ngờ sai chính tả.
     4. Khung hình chụp kiểm định (`hyperframes snapshot`) có dấu hiệu cắt chữ/lệch nút cần xác nhận trước khi xuất MP4.
     5. Mọi thao tác xóa file hiện có (bắt buộc hỏi theo quy tắc an toàn).
6. **Quy tắc chính tả & Lưu vết GitHub:**
   - Không dùng dấu em-dash (`U+2014`); dùng dấu chấm giữa `·` (`U+00B7`) khi đi với font `Mali`.
   - Sau mỗi phiên làm việc, bắt buộc ghi nhật ký vào `D:\Antigravity\reel-video-skills\CHANGES.log` và đẩy (`git commit + git push origin master` bằng `gh auth switch --user VoHangH4`) lên `VoHangH4/reel-video-skills`.

---

## Quy Trình 1 (Ưu Tiên): Ra Kịch Bản & Ghép Chính Giọng Ghi Âm Của Võ Hằng

Áp dụng khi Võ Hằng muốn làm video hướng dẫn (ngang `16:9` hoặc dọc `9:16`) bằng **chính giọng đọc của mình**:

### Bước 0 (BẮT BUỘC): Dựng File Thật Chạy Thật Trước Khi Làm Video & Kiểm Thử Thực Tế (Real-First Asset Gate)
Trước khi chụp ảnh minh họa, lên `storyboard.json` hoặc dựng bất kỳ video hướng dẫn công cụ / Google Trang tính / Web App / Email tự động nào, **tuyệt đối KHÔNG dựng màn hình HTML giả lập cục bộ hay chỉ kiểm thử lý thuyết**:
1. **Tạo file thật ngay trên Google Drive của Võ Hằng (`voh288256@gmail.com`):** Tạo sẵn Google Trang tính thật (100% dữ liệu mẫu giả lập sạch, có sẵn dropdown xác thực và tab `HuongDan_SuDung`), gắn trọn bộ mã `Code.gs` + `Index.html` (nếu là Web App), triển khai và chạy thử thật cho đến khi **0 lỗi đỏ (`SyntaxError`)** và bấm thử mọi nút hoạt động thật (lưu dòng vào bảng, gửi email thật về hộp thư test).
2. **Chụp màn hình trực tiếp từ chính file thật đó:** Toàn bộ ảnh bảng tính, giao diện Web App, thao tác bấm menu và email kết quả đưa vào video (cũng như ảnh ghép minh họa dưới bình luận) phải chụp thẳng từ chính file thật vừa chạy (che sạch thông tin cá nhân/tài khoản, giữ dòng chú thích ngoài mép `* Số liệu minh họa (bản demo)`).
3. **Sẵn sàng đường link `/copy` để Võ Hằng tặng khán giả ngay khi đăng video:** Lưu sẵn link file gốc và link `/copy` vào `handoff/VID-XX_CHOT.md` (giữ quyền riêng tư mặc định để Võ Hằng tự bật `Người xem` khi muốn chia sẻ), đảm bảo bản khán giả nhận được khớp 100% với hình ảnh trong video.
4. Trình kết quả Test Thật + link file thật + khung các bước làm cho Võ Hằng duyệt xong mới xuất Kịch bản quay/ghi âm ở Bước 1.

### Bước 0.5 (BẮT BUỘC · LUẬT CỨNG): Phỏng Vấn Lấy Tình Huống Thật Của Võ Hằng & Tư Duy Đạo Diễn 4 Nhịp
**Tuyệt đối KHÔNG tự bịa tình huống chung chung và KHÔNG viết kịch bản kiểu sách giáo khoa ("Bước 1 -> Bước 2 -> Bước 3" vô hồn).** Trước khi viết kịch bản cho bất kỳ video nào:
1. **Đặt 2 - 3 câu hỏi nhanh phỏng vấn Võ Hằng** để lấy đúng chất người thật:
   - *Tình huống đời thực nào khiến bạn từng bực mình / tốn thời gian với việc này?*
   - *Trước khi dùng AI, bạn từng làm thủ công ra sao hoặc sợ rủi ro gì?*
   - *1 câu đúc kết/góc nhìn thật của riêng bạn sau khi tự gỡ được việc này là gì?*
2. **Dựng kịch bản theo Khung Đạo Diễn 4 Nhịp Có Tính Người** (đúc kết từ nghiên cứu thực tế `@maztheanalsyt` & `Run By Linh`):
   - **Nhịp 1 — Nỗi đau thật / Đảo ngược nhận thức (`0 - 8s`):** Đưa ngay vào 1 tình huống cụ thể, có cảm xúc thật hoặc hệ quả rõ ràng (không mở đầu bằng *"Hôm nay mình hướng dẫn..."*).
   - **Nhịp 2 — Góc nhìn & Tư duy riêng của Võ Hằng (`8 - 18s`):** Giải thích *vì sao cách làm cũ bị mệt* và *nguyên tắc tư duy mới là gì* (đây là điểm giúp người xem nhớ **con người** đứng sau video).
   - **Nhịp 3 — Ứng dụng lõi (Tối đa 3 việc + Mẹo gỡ lỗi, `18 - 52s`):** Cho thấy **đầu vào lộn xộn biến thành kết quả gọn gàng cụ thể**; ưu tiên câu lệnh tiếng Việt trọn gói (người xem sửa tên thư mục/bảng ngay trong câu lệnh tiếng Việt, **không bắt sửa code lắt nhắt**); luôn nhắc mẹo **lỡ thấy lỗi đỏ thì chụp ảnh màn hình lỗi dán thẳng vào ChatGPT để tự sửa**.
   - **Nhịp 4 — Chốt tư duy nhẹ đầu & Cầu nối bình luận (`52 - 65s`):** 1 câu đọng lại tư duy cho người đi làm nhiều vai + dẫn gọn xuống bình luận ghim để tăng tỉ lệ lưu & chia sẻ.

### Bước 1: Chốt chủ đề & Xuất Kịch Bản Đọc Ghi Âm (Chuẩn Người Mới Học AI Cơ Bản)
1. **Chân dung khán giả mục tiêu (BẮT BUỘC bám sát khi viết mọi kịch bản):**
   - Phụ nữ văn phòng / kế toán / hành chính / mẹ bận rộn đang **mới học AI cơ bản**, **chưa từng viết code** và muốn tự làm 1 công cụ Apps Script / tự động hóa nhỏ phục vụ chính công việc hằng ngày của mình.
2. **6 Quy Tắc Viết Kịch Bản Cầm Tay Chỉ Việc (Beginner-First Script Rubric):**
   - **Cấm thuật ngữ lập trình gây "khớp":** Không dùng từ kỹ thuật khô cứng như *"tệp Mã.gs"*, *"hàm `nhacViecDenHan`"*, *"`MailApp.sendEmail`"*, *"GMT+7"*, *"nguồn sự kiện"* trong lời thoại. Thay bằng ngôn ngữ đời thường chỉ đúng mắt nhìn thấy (ví dụ: *"xóa mấy dòng tiếng Anh có sẵn ở ô trắng bên phải rồi dán đoạn code ChatGPT vừa trả ra"*).
   - **Công thức 3 ý tiếng Việt dặn ChatGPT (giúp người xem tự áp dụng cho bảng riêng của họ):** Luôn chỉ rõ chỉ cần dặn ChatGPT bằng tiếng Việt bình thường 3 ý: *(1) Bảng của mình có cột nào -> (2) Khi nào thì chạy -> (3) Muốn tự làm việc gì*, rồi nhấn mạnh **kết quả ChatGPT trả ra là 1 đoạn code sẵn dùng, phải bấm nút `Sao chép mã` ở góc trên khung code (KHÔNG tự kéo chuột bôi đen kẻo thiếu dấu ngoặc `}` cuối cùng gây lỗi đỏ `SyntaxError` và mờ nút Chạy)**.
   - **Cảnh báo trước "Điểm hay bị dừng giữa chừng" (Màn hình cấp quyền Google):** Với mọi video Apps Script, **bắt buộc dặn trước** lúc bấm Chạy lần đầu Google sẽ hiện cảnh báo *"Ứng dụng chưa được xác minh"* -> trấn an người mới đừng sợ (vì code do chính mình tạo cho file của mình), chỉ rõ bấm **`Nâng cao -> Đi tới dự án -> Cho phép`**.
   - **Chỉ cách tự gỡ lỗi bằng ChatGPT trong 10 giây:** Dặn rõ nếu lỡ thấy ô báo lỗi màu hồng/đỏ ở góc dưới màn hình Apps Script -> bấm nút **`Sao chép`** ngay trên ô lỗi đó, dán ngược lại vào ChatGPT và nhắn *"Sửa lại trọn vẹn đoạn code giúp tôi"* -> bấm Sao chép mã dán lại là chạy.
   - **Có bước chạy thử kiểm chứng ngay:** Nhắc người xem gõ thử 1 dòng ngày hôm nay bằng chính email của mình rồi bấm Chạy để tận mắt thấy email bay vào hộp thư -> tạo cảm giác tự tin trước khi cài hẹn giờ tự động.
   - **Câu ngắn, nhịp tự nhiên & khóa cứng độ dài chuẩn Reels bật view (`110 - 150 từ` -> `35 - 50 giây`, cập nhật PDCA 22/12):** Bắt buộc đếm chính xác số từ trước khi xuất kịch bản ghi âm cho Reels để tối ưu tỷ lệ xem hết & xem lặp (chỉ kéo tới `60 - 75 giây` khi thật sự cần cho bài hướng dẫn nhiều bước, tuyệt đối không để vượt `240 từ` gây kéo dài 2 - 3 phút); mỗi đoạn 1 - 2 câu ngắn gọn để Võ Hằng đọc liền 1 mạch.
3. **Xác định định dạng:** Ngang `16:9` khung lớn làm mặc định cho bài hướng dẫn thao tác máy tính, hoặc Dọc `9:16` cho Facebook Reels ngắn `35 - 50s` (tối đa `60 - 75s` với bài nhiều bước).
4. **DỪNG CHỜ VÕ HẰNG GỬI FILE GHI ÂM** (`.m4a`, `.mp3`, `.wav`, `.ogg`, `.mp4` thả trực tiếp vào chat, lưu trong `output/`, hoặc tải lên `skill-video-vohang/01_Video_Tho/`).

### Bước 2: Hậu Kỳ Giọng Thật & Căn Mốc Tự Động (`prep_user_voice.py`)
Chạy 1 lệnh duy nhất để lọc ù nền, nén đều âm lượng, chuẩn hóa `-16 LUFS` (`48 kHz` stereo) và căn mốc thời gian từng từ/từng câu bằng `faster-whisper`:
```powershell
python "D:\Antigravity\reel-video-skills\04-vohang-reel-studio\scripts\prep_user_voice.py" --input "<duong-dan-file-ghi-am>" --project "D:\Antigravity\reel-video-skills\output\<YYYYMMDD-slug>"
```
*(Thêm cờ `--trim-silence` nếu muốn tự rút gọn các khoảng im lặng dài quá `0.8s` khi lấy hơi).*
- Đầu ra:
  - `assets/audio/voice_vohang_clean.wav` (giọng thật sạch sẵn sàng ghép video).
  - `assets/audio/_user_voice_timeline.json` (mốc giây từng câu chính xác đến `0.01s`).

### Bước 3: Chụp Màn Hình Thật + Biên Dịch & Trình Cổng Duyệt
1. Dùng Subagent `browser` (`Model: "flash"`) hoặc ảnh chụp màn hình thật mới nhất, cắt tràn khung `1720x864` (bỏ vùng trống thừa, che mờ 100% thông tin cá nhân/avatar).
2. Điền mốc giây từ `_user_voice_timeline.json` vào `<project>/storyboard.json` (gắn `voiceover_file: "assets/audio/voice_vohang_clean.wav"`).
3. Biên dịch sang HyperFrames:
   - **Bản Ngang `16:9` khung lớn:**
     ```powershell
     python "D:\Antigravity\reel-video-skills\04-vohang-reel-studio\scripts\compile_landscape_huong_b.py" --storyboard "<project>\storyboard.json"
     ```
   - **Bản Dọc `9:16` Facebook Reels (Nắng Mai Tối Giản 4 thành phần — chỉ giọng đọc):**
     ```powershell
     python "D:\Antigravity\reel-video-skills\04-vohang-reel-studio\scripts\compile_reel_minimal_a.py" --storyboard "<project>\storyboard.json"
     ```
   - **Bản Dọc `9:16` Hybrid Có Mặt Thật · Tổng Quản Đạo Diễn Chuẩn Maz v4 (Giấy Vẽ Màu Nước 2 `theme: "watercolor_paper"` Đồng Bộ `byvohang.com` + Tách Nền Ảnh 1 Cửa Sổ Cây Xanh + 5 Bố Cục Linh Hoạt `L1–L5` + Màn Kết Đứng `9:16`):**
     - **Kiến trúc Tổng Quản (KHÔNG tách thành 4 skill rời):** Đọc `references/director_playbook.md` để chẩn đoán khách quan 1 trong 4 dạng video (`D1` Giải pháp thực chiến / `D2` Listicle công cụ / `D3` Phản biện tư duy / `D4` Mẹo nhanh 30-45s), sau đó xuất **Bảng Chọn Từng Shot** để Võ Hằng duyệt từng phân đoạn trước khi biên dịch.
     - **Cấu hình mặc định bắt buộc trong `meta` của `storyboard.json` cho mọi tập mới:** `"theme": "watercolor_paper"`, `"speaker_window_mode": "balanced"` (khung mặt `700x822px` cân đối).
     - **Tách nền & căn khung chuẩn (khóa cứng đồng bộ từ Tập 3):** Luôn tách nền sang Ảnh 1 cửa sổ cây xanh (`resources/backdrops/bg_window_pothos_01.jpg`, hoặc ảnh thật khác do Võ Hằng chỉ định), quét toàn bộ đầu/cuối các đoạn cắt bỏ sạch khoảnh khắc quay đầu, và crop cắt ngang ngực trên tránh lộ áo trong nhăn:
       ```powershell
       python "D:\Antigravity\reel-video-skills\04-vohang-reel-studio\scripts\matte_speaker_backdrop.py" --video "<aroll_cut_rawbg.mp4>" --audio "<voice_clean.wav>" --bg "D:\Antigravity\reel-video-skills\04-vohang-reel-studio\resources\backdrops\bg_window_pothos_01.jpg" --out "<aroll_matted.mp4>"
       ```
     - **Biên dịch Hybrid Maz v4 (đủ 5 bố cục `L1–L5` & 7 hiệu ứng `E1–E7` trên 1 trình biên dịch duy nhất):**
       - `L1: hero_full` (mặt toàn màn hình + `hook_overlay` dòng nhấn `Mali` `3-4.2s` đầu + `hero_zoom`/`punch_in`, phụ đề `#1F3A2E` tại `y=1410px` thoáng dưới cằm).
       - `L2: chapter_reveal` (nhịp mở mục lớn `1.5-2.5s` trên mặt toàn màn hình + thẻ preview dưới cổ `y=1500px`, không che cằm/miệng).
       - `L3: split_screen` (nền Giấy màu nước 300gsm loang xanh lá nhẹ + tiêu đề `Be Vietnam Pro` & từ khóa `Mali` quẹt bút nhớ + màn hình thật **co ôm sát tỷ lệ ảnh thật** không viền trắng thừa + phụ đề `#1F3A2E` căn giữa khe + khung mặt cân đối **`700x822px`** qua `speaker_window_mode: "balanced"`, tối đa 1-2 cảnh liên tiếp).
       - `L4: screen_focus` (**ẨN HẲN MẶT** · nền Giấy màu nước 300gsm + khung màn hình thật phóng lớn ôm sát tỷ lệ tối đa `996x760px` + vòng khoanh đất nung `#A84F2F` + `cursor_click` con trỏ bấm nút + dòng chú giải đáy `focus_meta` + `soft_pop.wav`; dùng khi cần đọc rõ số liệu/code/nút nhỏ VÀ làm **bộ lọc tự động giấu jump-cut hoặc đoạn mặt quay chưa ưng**).
       - `L5: maz_prompt` (thẻ giấy kem `#FCFBF7` đặt trong `L3` hoặc `L4`, ghi chú đầu viết tay `Mali`, 1 khung viền đất nung `#A84F2F` mảnh khoanh dòng chốt, 0% hộp màu AI).
       ```powershell
       python "D:\Antigravity\reel-video-skills\04-vohang-reel-studio\scripts\compile_reel_hybrid_maz.py" --storyboard "<project>\storyboard.json"
       ```
     - **Luật khóa phạm vi & 5 Cửa Chốt Cứng:** Không sửa đè `compile_reel_minimal_a.py`; mọi nâng cấp Hybrid có mặt chỉ cập nhật tương thích ngược trên `compile_reel_hybrid_maz.py`. **TUYỆT ĐỐI tuân thủ 5 Cửa Chốt:** *(1) Chẩn đoán Dạng Video -> (2) Bảng Chọn Từng Shot để Võ Hằng chọn bố cục từng đoạn -> (2.5) Khóa Kiểm Định Bản Cắt Thô (`scripts/audit_rough_cut.py`): bắt từ kéo dài `> 0,45s` & cụm lặp, BẮT BUỘC nghe trực tiếp 100% file MP3 sau cắt (không chỉ tin Whisper), quét dày `0,25s/khung` mọi đoạn lộ mặt (bám dấu hiệu mỉm cười chuyển đoạn của Võ Hằng để giữ 0% quay đầu) và xuất file bản cắt thô ngắn để đối chiếu -> (3) Cổng Duyệt Dải Ảnh Mở Toàn Bộ · BẮT BUỘC DỪNG CHỜ VÕ HẰNG GÕ CHỐT trước khi chạy `hyperframes render` -> (4) Render MP4, kiểm định khung giải mã + nghe lại âm thanh giải mã từ chính MP4 & đẩy GitHub.*
     - **5 Luật cốt lõi đúc kết từ Tập 3 & Tập 4 (BẮT BUỘC giữ cho mọi tập sau):**
       1. **0% thẻ hộp màu AI & 0% màu phẳng gắt:** 100% khung minh họa là **ảnh chụp màn hình thật ôm sát tỷ lệ** đặt trên **Giấy vẽ màu nước 300gsm loang xanh lá cực nhẹ** + chữ viết tay `Mali` + không dùng ký tự `&` (luôn ghi `và`).
       2. **Minh bạch số liệu minh họa (`demo_badge`):** Mọi cảnh hiển thị bảng số liệu tài chính mẫu bắt buộc gắn dòng chú thích viết tay nhỏ ngoài mép trên-phải `* Số liệu minh họa (bản demo)` (không đóng hộp viên thuốc AI đè lên bảng).
       3. **Chuẩn Google Sheets Tiếng Việt (`vi_VN`) khi viết Apps Script & Prompt:** Tự kiểm tra locale dùng dấu chấm phẩy `;` trong `SUMIFS`/`IFERROR`, khóa định dạng `@` cho ô tháng, giữ nguyên cột công thức sẵn và gắn sẵn Dropdown + Bộ lọc ở bảng mẫu.
       4. **Bài test Văn Nói Đời Thường & Chống "Hiền/Đều" (Cập nhật PDCA 22/12):** Cấm từ văn viết cứng miệng; **show thành phẩm chạy thật ngay trong `0 - 3 giây đầu`** (không để mặt tĩnh chờ quá 3 giây); đổi bố cục/zoom nhẹ mỗi **`3 - 4 giây`** (không lặp cùng 1 bố cục quá 2 cảnh liên tiếp); ưu tiên `screen_focus` ẩn mặt để phóng to giá trị và che sạch vết cắt jump-cut.
       5. **Tách nền Ảnh 1 & Cắt khung sạch:** Luôn tách nền sang Ảnh 1 cửa sổ cây xanh (đồng bộ nhận diện) trừ khi Võ Hằng yêu cầu giữ phông thật; quét cắt bỏ mọi giây quay đầu, crop cắt ngang ngực trên tránh nhăn áo, và tuyệt đối không để thẻ/bảng che cằm hoặc miệng.
4. Chạy `npx --yes hyperframes check --json` (bắt buộc `0` lỗi lint, `0` lỗi audio) và `npx --yes hyperframes snapshot` chụp từng bước, xuất Artifact Cổng duyệt mở cạnh khung chat.

### Bước 4: Xuất MP4 Full HD, Kiểm Định, Ghi Log & Đồng Bộ GitHub
1. Sau khi Võ Hằng duyệt:
   ```powershell
   Set-Location "<project>\hf_build"
   npx --yes hyperframes render --quality looks --output "<project>\<Ten-Video>.mp4"
   Copy-Item "<project>\<Ten-Video>.mp4" "D:\Antigravity\reel-video-skills\output\CHOT-<Ten-Video>.mp4" -Force
   ```
2. Kiểm tra `ffprobe` + `volumedetect` + giải mã 2 khung hình kiểm chứng từ MP4 thật.
3. Ghi nhật ký `CHANGES.log`, chạy `gh auth switch --user VoHangH4` và `git commit` + `git push origin master` lên `VoHangH4/reel-video-skills`.
4. Hỏi Võ Hằng có cần tải bản chốt lên `skill-video-vohang/02_Video_Thanh_Pham/` trên Google Drive không.

---

## Quy Trình 2: Dựng Video Có Mặt Thật (`aroll.mp4`, 4 Chế Độ `speaker_layout`)
Khi Võ Hằng gửi video quay mặt thật:
1. Chạy `scripts/auto_draft_storyboard.py --raw-video "<video>" --project "<project>"` để cắt câu nói vấp lặp lại tự động.
2. Tra nhạc/SFX/B-roll qua `scripts/query_catalog.py` và tải cache bằng `scripts/fetch_drive_assets.py`.
3. Xử lý hình ảnh người nói qua `scripts/process_speaker_video.py` (mặc định `01_Moc_Sang_Am_Nhanh`, hoặc trang điểm AI `02_Trang_Diem_Moi_Hong_Gom_Toc`).
4. Chọn `speaker_layout` từng cảnh (`hero` / `pip_left` / `bottom_card` / `hidden`), chạy `scripts/render_storyboard_preview.py` trình duyệt rồi kết xuất MP4.

---

## Khi Bổ Sung Tài Nguyên Mới Vào Kho Google Drive `skill-video-vohang`
```powershell
python "D:\Antigravity\reel-video-skills\04-vohang-reel-studio\scripts\clone_and_sync_drive.py" --rescan
```

---

## Quy Tắc Khóa Phạm Vi & Tối Ưu Tốc Độ Xưởng Video (Cố Định)
1. **Chống kịch bản cứng kiểu giáo án (Tư duy đạo diễn kiểu Maz + Chất người Võ Hằng):**
   - **Cấm bỏ qua Bước 0.5:** Tuyệt đối không viết kịch bản hoàn chỉnh trước khi hỏi 2–3 câu về trải nghiệm thật của Võ Hằng cho đúng tập đó.
   - **Cấm mở bài văn mẫu chung chung** (*"Có bao giờ bạn..."*, *"Cuối tháng mở bảng ra..."*): Bắt buộc mở bằng **1 sự thật cá nhân / trải nghiệm thật** (*"Mình làm kế toán..."*, *"Mình từng bỏ cuộc mấy lần..."*).
   - **Cấm đọc liệt kê khô khan *"Một:... Hai:... Ba:..."*:** Kể theo mạch **Tư duy giải quyết vấn đề** (*vì sao giữ cái cũ, chế thêm cái gì*) rồi chỉ cách làm bằng giọng nói chuyện tự nhiên với người bạn ngồi cạnh; kết bằng **1 đúc kết thật về cách sống/làm việc**.
2. **Tách cứng Khuôn cố định khỏi Dữ liệu từng tập:** Không sửa `compile_reel_minimal_a.py` / `compile_landscape_huong_b.py` khi sản xuất tập mới (trừ khi Võ Hằng yêu cầu đổi hệ thống). Tập mới chỉ tạo thư mục riêng `output/<YYYYMMDD-slug>/` gồm `storyboard.json`, ảnh thật và file tiếng.
2. **Xử lý giọng thật 1 lượt & rút gọn chuẩn Reels không mất lời:**
   - Chỉ chạy Whisper **1 lần duy nhất** trên file thu gốc; khi cắt câu vấp, siết khoảng nghỉ (`> 0.35s` -> `0.16s`) hoặc tăng tốc nhẹ (`1.06x - 1.12x` bằng `atempo` giữ nguyên cao độ giọng), tính lại mốc phụ đề trực tiếp bằng toán học (chỉ mất `3 - 5 giây`).
   - Giữ riêng file gốc, file `_clean.wav` và file `_fast112.wav` để quay lại bản cũ trong 5 giây nếu cần.
3. **Cổng xem thử giá rẻ (10 giây) trước khi render MP4 (2 phút):**
   - Bắt buộc chạy `hyperframes snapshot` xuất bảng 8 khung hình (`contact-sheet.jpg`), tự kiểm tra mắt thường từng khung (mã lệnh đồng bộ, che mờ thông tin cá nhân, vị trí khoanh vàng) và trình Võ Hằng duyệt trước khi chạy `hyperframes render`.
4. **Đẩy Git sau mỗi lần nâng cấp skill / hoàn tất tập:** Dùng `git -c http.sslBackend=openssl push origin master` để đồng bộ cả máy văn phòng và máy ở nhà.

---

## Quy Chuẩn Bật View Reels Vượt Trần 800 Views (Cập Nhật PDCA 22/12/2026)
*(Đúc kết trực tiếp từ dữ liệu đo 12 Reels thật của Võ Hằng: tỷ lệ tương tác người quen đạt 6–7% nhưng bị chặn trần ở 490–809 views do 3 giây đầu là mặt tĩnh, thời lượng dài > 60s và thiếu lý do để người lạ comment/lưu video. Áp dụng bắt buộc cho cả kịch bản mới LẪN hậu kỳ trên video gốc đã quay sẵn mà KHÔNG cần bắt Võ Hằng quay lại mặt:)*

1. **Proof-First Visual Hook ngay `0 - 3 giây đầu`:** Không mở đầu bằng mặt tĩnh nói đều đều. Trong 3 giây đầu, phủ ngay B-roll / ảnh động thành phẩm chạy thật (ví dụ bấm Gửi Form -> đếm 5 giây -> Email bật ra) hoặc cắt **Cold Open** 1 câu đắt nhất dài 3–4 giây lên đầu kèm tiêu đề ngắn nổi bật, sang giây thứ 3–4 mới cắt vào mặt thật.
2. **Trục Tư duy Nguyên bản (First Principles):** Ưu tiên mở bằng việc phá 1 giả định quen thuộc của đám đông (*"cứ tưởng phải mua phần mềm đắt tiền / cài công cụ phức tạp..."*) rồi bóc về giải pháp tối giản 0đ từ đúng công cụ quen tay.
3. **Nhịp dựng chặt (`35 - 50 giây`) & đổi khung hình mỗi `3 - 4 giây`:** Cắt sát mọi khoảng im lặng `> 0,25s`; luân phiên nhịp nhanh giữa demo toàn màn hình (`L4`), mặt thật zoom nhẹ `100% -> 106%` (`L1`), và chia khung/thẻ chữ (`L3/L5`) để giữ tỷ lệ xem hết và xem lặp.
4. **Thẻ mở rộng nhóm nghề (đẩy trần sang người lạ):** Với mọi video ứng dụng thực tế, chèn 1 thanh thẻ gọn phía trên nêu 3–4 nhóm nghề dùng được (ví dụ `Dùng được cho: Giáo viên · Nhân sự · Kế toán · Bán hàng`) ngay trong hậu kỳ nếu lời thoại gốc chưa kịp nhắc đủ.
5. **CTA kích Comment từ khóa & Lưu video (0 nhắc tiền trên Reels):** Ở 3 giây cuối trước màn chữ ký `VÕ HẰNG · MẸ XANH LÁ`, chèn thẻ kêu gọi siêu nhẹ không áp lực bán hàng (ví dụ `Lưu video hoặc gõ "Form" bên dưới -> Nhận câu lệnh mẫu 0đ`), đồng bộ với Caption và Bình luận #1 để tạo cú hích bình luận trong 60 phút đầu. **Tuyệt đối không ghi số tiền/học phí** trên lời thoại, phụ đề hay caption Reels để tránh bị thuật toán bóp phân phối.


---

## Quy Chuẩn Hậu Kỳ Giọng Nét, Màu Sắc 60-30-10 & Checklist Nhắc Quay Bắt Buộc (Cập Nhật Từ Tập 6 · 22/12/2026)

### 1. BẮT BUỘC đính kèm "Checklist 30 Giây Trước Khi Bấm Quay" ở cuối MỌI kịch bản
Vì hiện Võ Hằng chưa có không gian tường trống cố định, mỗi khi giao kịch bản mới phải đính kèm sẵn khung nhắc nhanh 3 mục:
- **Trang phục (khớp nền Cửa Sổ Trầu Bà + Giấy Màu Nước 2):**
  - *Nên mặc:* **Đỏ đô / đỏ rượu trầm** (ưu tiên số 1, tương phản đẹp nhất với lá trầu bà xanh và nổi trên Facebook Light Mode), **Nâu đất / cam cháy trầm**, hoặc **Xanh navy trầm**.
  - *Tránh mặc:* **Xanh lá / xanh rêu** (hòa vào cây nền & thanh phụ đề), **Trắng tinh / trắng ngà** (dễ nhợt nhạt, chìm vào khung cửa sổ sáng & nền `#ECEBE3`), **Xanh dương neon chói**.
- **Ánh sáng & Góc máy:** Đặt điện thoại gần vừa đủ (hoặc quay camera sau xuôi sáng), giữ đầu thoáng khoảng `15–20%` mép trên, tránh đặt đồ màu gắt (hoa giả, túi bút) ngay sau vai.
- **Âm thanh:** Tắt/quay hướng quạt không thổi vào mic, kẹp mic cài áo nếu có, ngắt nghỉ nhẹ giữa từng câu (vấp cứ đọc lại nguyên câu đó để cắt sạch).

### 2. Khóa Cứng Hệ Màu `60 - 30 - 10` (Đồng Bộ `byvohang.com` & Facebook Reels)
- **60% Nền:** Giấy Màu Nước 2 (`resources/backdrops/paper_watercolor_sage_wash.png`) cho toàn bộ slide UI + Nền Cửa Sổ Trầu Bà (`resources/backdrops/bg_window_pothos_01.jpg`, cắt 70% trên + bokeh nhẹ) tách nền mượt (`MediaPipe` + EMA chống nhấp nháy) kèm nâng sáng ấm mặt cho cảnh người nói.
- **30% Chủ đạo:** Xanh rêu đậm (`#1B3B2B`) cho thanh phụ đề (`>= 480px`), tiêu đề chính, khung email/UI và logo tròn.
- **10% Điểm nhấn:** Đỏ đô / đất nung (`#9E2A2B` / `#B85D3B`) cho trang phục/điểm nhấn, vàng bơ nhạt (`#EFE3B4`) cho nét gạch nhấn từ khóa trên nền giấy (bỏ hoàn toàn hộp chữ nền cam/vàng nặng nề).

### 3. Cold Open Khớp 1-1 Hình & Tiếng + Chuỗi Lọc Giọng Nét `v2` (Cho Video 0% BGM)
- **Cold Open `0–5s` bắt buộc khớp 1-1:** Khi đưa kết quả chạy thật lên đầu video, phải cắt đúng câu thoại nói về kết quả đó lên giây `0.0s` (tuyệt đối không để hình demo kết quả chạy đè lên câu kể chuyện khác).
- **Chuỗi lọc âm thanh chuẩn cho video 0% BGM (áp trực tiếp khi xuất MP4):**
  ```text
  highpass=f=100,lowpass=f=11000,afftdn=nr=14:nf=-28:tn=1,
  equalizer=f=300:t=q:w=1.4:g=-2.5,equalizer=f=3200:t=q:w=1.2:g=3.2,
  equalizer=f=6500:t=q:w=1.5:g=1.5,
  acompressor=threshold=-20dB:ratio=2.8:attack=8:release=120:makeup=2,
  agate=threshold=-42dB:ratio=2.2:attack=5:release=90,
  loudnorm=I=-16:TP=-1.5:LRA=7
  ```
  *(Cắt ồn nền + đóng cổng tạp âm ở khoảng nghỉ + giảm vang phòng `300Hz` + đẩy độ rõ chữ `3.2kHz` + chuẩn hóa `-16 LUFS`.)*

### 4. Vòng Lặp PDCA Đo View & Cải Tiến Cấu Trúc (Bắt Buộc Sau Mỗi Tập)
- **Đo thật sau `48 giờ` đăng & tổng kết mỗi `3–5 tập`:** Trước khi khởi động tập mới, đọc kết quả đo từ Sở chỉ huy PDCA (`views`, `bình luận`, `lượt lưu`, `số người gõ từ khóa / bấm Form`).
- **Chẩn đoán theo 3 ngưỡng rõ ràng để sửa đúng chỗ (không sửa cảm tính):**
  1. *View chạm trần thấp (`< 500 views`):* Rà lại **3 giây đầu** (Cold Open đã khớp 1-1 hình-tiếng chưa, 3 giây đầu có mảng màu tương phản đủ nổi trên Facebook Light Mode chưa, chủ đề có đang bị lặp chuỗi cùng 1 công cụ gây nhờn vị không).
  2. *View khá nhưng ít bình luận / lưu:* Siết lại **Lớp 3 (thẻ mở rộng 3–4 nhóm nghề)** và **Lớp 4 (CTA siêu nhẹ gõ 1 từ khóa nhận câu lệnh/mẫu 0đ)**; kiểm tra xem có lỡ nhắc tiền hoặc từ kỹ thuật làm người xem ngại tương tác không.
  3. *Có bình luận hỏi lặp lại 1 vướng mắc thật:* Đưa thẳng câu hỏi đó thành chất liệu tập kế tiếp hoặc nâng cấp thành quy chuẩn mới.
- **Khóa ngược cải tiến vào `SKILL.md` + đẩy GitHub:** Bất kỳ thay đổi cấu trúc/hậu kỳ nào chứng minh kéo view hoặc tăng tương tác đều cập nhật thẳng vào `SKILL.md` và đẩy `origin master` để cả 2 máy tự động áp dụng cho các tập sau.
