# Sổ Tay Đạo Diễn Nghiêm Khắc · Võ Hằng Video Studio (`vohang-reel-studio`)

Tài liệu quy chuẩn bắt buộc cho **Skill Tổng Quản `vohang-reel-studio`**. Mọi kịch bản, bản cắt quay thô và bảng phân cảnh (`storyboard.json`) cho Facebook Reels / YouTube Shorts của **Võ Hằng · Mẹ Xanh Lá** phải đi qua bộ lọc chẩn đoán và ma trận 4 dạng · 5 bố cục · 7 hiệu ứng dưới đây trước khi chụp ảnh duyệt và xuất MP4.

---

## 1. Ma Trận 4 Dạng Video Chủ Đạo (Chẩn Đoán Khách Quan Tại Cửa 1)

Khi nhận chủ đề, kịch bản hoặc video quay thô, Tổng Quản phân tích mục tiêu giá trị của bài và đề xuất **1 dạng phù hợp nhất** (kèm 1 phương án thay thế nếu cần):

| Dạng | Tên gọi & Đặc trưng | Tỷ lệ Mặt / Ẩn Mặt | Nhịp độ & Thời lượng chuẩn | Khi nào chọn? |
|---|---|---|---|---|
| **D1** | **Giải pháp thực chiến 1 bài toán** *(Web App, Dashboard, Apps Script — phễu chủ lực)* | ~50% Hiện mặt (`L1`+`L3`) · ~50% Ẩn mặt (`L4`+`L5`) | `65 – 82s` · tốc độ `1.08x – 1.12x` | Khi bài đi từ 1 nỗi đau công việc thật -> 1 thành phẩm cụ thể -> 3 bước ngắn + mẹo gỡ lỗi. |
| **D2** | **Listicle công cụ / tính năng** *("3–4 cách AI gỡ việc trên Google Sheet...")* | ~55% Hiện mặt (`L1`+`L2`+`L3`) · ~45% Ẩn mặt (`L4`) | `60 – 85s` · dùng `L2 chapter_reveal` đánh số `1-2-3-4` | Khi nội dung liệt kê 3–4 tính năng/mẹo độc lập kéo lượt Lưu cao. |
| **D3** | **Phản biện & Tư duy làm việc** *("Đừng soi lệch vài chục nghìn...", "Không phải bạn lười...")* | ~70% Hiện mặt (`L1` + Punch-in) · ~30% Thẻ chữ/Bảng ẩn mặt (`L4`/`L5`) | `45 – 70s` · câu ngắn dứt khoát | Khi bài tập trung xây dựng góc nhìn thương hiệu cá nhân và đảo ngược nhận thức. |
| **D4** | **Mẹo siêu nhanh 1 thao tác** *(1 phím tắt / 1 hàm / 1 cách sửa lỗi 10 giây)* | ~20% Hiện mặt (`3s` đầu + `5s` cuối) · ~80% Ẩn mặt (`L4` Zoom sâu) | `30 – 48s` · vào màn hình ngay giây `2–3` | Khi giải quyết gọn 1 vướng mắc kỹ thuật cụ thể cần nhìn rõ từng cú bấm. |

---

## 2. 5 Kiểu Bố Cục Khung Hình (`L1 – L5`) & Luật Chuyển Nhịp

| Mã | `visual_type` trong `storyboard.json` | Cấu trúc khung hình `1080x1920` | Khi nào BẮT BUỘC dùng | Khi nào TRÁNH dùng |
|---|---|---|---|---|
| **L1** | `hero_full` | Mặt toàn màn hình (phông Ảnh 1 cửa sổ cây xanh, cắt ngang ngực trên sạch áo trong nhăn) + tùy chọn `hook_overlay` (`3–4.2s` đầu), `hero_zoom` / `punch_in`, phụ đề `y=1410px` thoáng dưới cằm. | Mở bài Hook (`0–8s`) & Chốt tư duy cuối (`Hồi 4`) khi biểu cảm đẹp, mắt nhìn thẳng. | Đoạn nhắc tới số liệu chi tiết, cột bảng, dòng code, hoặc đoạn có jump-cut mạnh / mặt quay chưa ưng. |
| **L2** | `chapter_reveal` | Mặt toàn màn hình + **Tiêu đề chuyển chương lớn** (số mục Vàng Nắng Mai) + **Thẻ ảnh preview nhỏ trồi gọn dưới ngực (`top: 1460px`, tuyệt đối không che cằm/miệng)** trong `1.5–2.5s` kèm `soft_pop`. | Đánh dấu chuyển hồi lớn (từ Nỗi đau -> Thành phẩm -> Bước 1/2/3) trong D1 & D2. | Không giữ quá `3s` (chỉ dùng như nhịp gõ chuyển chương gọn). |
| **L3** | `split_screen` | Nền Xanh Rừng Sâu `#0D261C`, tiêu đề Editorial trên cùng, màn hình thật `920x860` ở giữa (kèm `demo_badge`, `focus_ring`, `zoom`), phụ đề giữa khe, khung mặt co gọn **`480x564px`** (`speaker_window_compact: true`, 0% dải mờ trái/phải) ở dưới. | Khi cần vừa thấy biểu cảm Võ Hằng vừa giải thích góc nhìn đi kèm 1 bảng/thẻ tổng quan. | **KHÔNG lặp quá 2 cảnh liên tiếp (hoặc > 15s)**; KHÔNG dùng ở cảnh có jump-cut mạnh dễ giật mặt. |
| **L4** | `screen_focus` | **ẨN HẲN MẶT NGƯỜI NÓI.** Nền Xanh Rừng Sâu `#0D261C`, tiêu đề Editorial trên cùng, khung màn hình phóng lớn **`960x960px`** ở trung tâm vùng vàng an toàn (`top: 380px`), hỗ trợ `demo_badge`, `focus_ring`, `zoom` sâu, và **`cursor_click`** (con trỏ di chuyển bấm nút + ripple + `ui_click`), phụ đề `top: 1380px`. | 1. Khi cần đọc rõ con số thật, 7 cột Sheet, dòng code, nút bấm, hộp lỗi đỏ.<br>2. **BỘ LỌC BẢO VỆ HÌNH ẢNH:** Tự động ẩn mặt ở mọi cảnh có vết cắt nối jump-cut, đoạn mặt quay chưa đẹp, hoặc giọng nói hơi hiền cần kéo nhịp sắc. | Không ẩn mặt quá `20–25s` liên tục (sau 1–2 cảnh `L4`, quay lại `L3` hoặc `L1` để giữ kết nối con người). |
| **L5** | `maz_prompt` *(card_type trong `L3` hoặc `L4`)* | Thẻ giấy kem sáng `#F3F2EE` tối giản, chữ đen rõ, 1 khung đỏ mảnh khoanh dòng chốt (0% hộp màu pastel AI). | Trình bày câu lệnh mẫu gửi ChatGPT/Gemini hoặc 3 gạch đầu dòng cốt lõi. | Không nhồi quá 45 từ lên 1 thẻ (đảm bảo đọc dễ trên màn hình điện thoại). |

---

## 3. 7 Nhóm Hiệu Ứng Chống "Hiền / Đều" (`E1 – E7`)

1. **`E1 · Cắt sạch hơi chết (Tight Cut):** Bỏ toàn bộ khoảng im lặng `> 0.3s`, bỏ câu đệm sáo rỗng, giữ tốc độ nói tự nhiên `1.08x – 1.12x` (bảo toàn cao độ giọng thật).
2. **`E2 · Đổi cỡ khung mặt (Hero Zoom / Punch-In):** Cảnh `hero_full` dài `> 4s` bắt buộc có `hero_zoom` mượt (`1.00 -> 1.06`) hoặc `punch_in` nhảy cỡ nhẹ `+6%` tại mốc chuyển câu để mắt người xem không bị tĩnh lì.
3. **`E3 · Zoom cận kiểu Screen Studio:** Mỗi cảnh bảng/code (`L3` / `L4`) có zoom mượt `1.14x – 1.32x` vào đúng vùng `focus_ring` ngay câu nhắc đến chi tiết đó.
4. **`E4 · Con trỏ chuột dẫn mắt (`cursor_click`):** Trượt mũi tên chuột tới đúng nút bấm (`▶ Chạy`, `Sao chép`, `Triển khai`) hoặc con số chốt (`732.000.000 đ`), tạo vòng gợn sóng vàng + tiếng `ui_click` mảnh.
5. **`E5 · Phụ đề nhấn từ khóa (`[[từ khóa]]`):** 1–2 dòng ngắn gọn (`6–10 chữ/nhịp`), nhấn màu Vàng Nắng Mai `#F9D17A`, luôn nằm dưới cằm và trên vùng caption Facebook Reels.
6. **`E6 · Nhãn minh bạch dữ liệu (`demo_badge`):** Mọi cảnh hiển thị bảng số liệu tài chính minh họa **bắt buộc gắn nhãn góc trên-phải `BẢN DEMO · SỐ LIỆU MINH HỌA`** để bảo vệ tính trung thực nghề kế toán và tránh khán giả soi nhầm thu nhập thật.
7. **`E7 · Micro-SFX 0% BGM:** Tắt hoàn toàn nhạc nền (0% BGM) cho video hướng dẫn Reels; chỉ dùng đúng 3 tiếng mảnh `ui_click.wav` (bấm nút), `soft_pop.wav` (bật thẻ/chuyển `L4`), và `soft_chime.wav` (chân ký Outro 2A).

---

## 4. Bộ Câu Hỏi Phản Biện Cứng Của Tổng Quản (Bắt Buộc Chấm Trước Cửa 2)

Trước khi gửi **Bảng Chọn Từng Shot** cho Võ Hằng, Tổng Quản tự kiểm tra trung thực và **báo thẳng nếu vi phạm**:
1. **Bài test 3 giây đầu (Chống hiền & Chống lướt tắt tiếng):** `0–4s` đã có dòng Hook chữ to rõ hoặc cú chạm nhận thức chưa? Có bị mở bài văn mẫu chung chung không?
2. **Bài test 10 giây (Thấy giá trị sớm):** Thành phẩm / con số kết quả có xuất hiện trước giây thứ `12` chưa? (Cấm kéo dài dẫn chuyện quá `15s` mới cho thấy kết quả).
3. **Bài test Đổi nhịp (Chống đều):** Có bị lặp cùng 1 bố cục `split_screen` quá `2 cảnh` (hoặc `> 15s`) liên tiếp không? Nếu có -> bắt buộc đổi xen kẽ `L4 screen_focus` hoặc `L2 chapter_reveal`.
4. **Bài test Bộ lọc Hình ảnh & Vết cắt:** Đã quét toàn bộ đầu/cuối từng đoạn cắt để phát hiện cảnh **quay đầu**, **nhăn áo** (cắt ngang ngực trên), **bảng che cằm/miệng**, và **vết cắt jump-cut** chưa? Các cảnh có vết nối mạnh đã được đẩy sang `L4 screen_focus` (ẩn mặt) chưa?
5. **Bài test Minh bạch & Quyền riêng tư:** Toàn bộ ảnh thật đã che/cắt sạch avatar/email cá nhân chưa? Các bảng số minh họa đã có nhãn `BẢN DEMO · SỐ LIỆU MINH HỌA` chưa?

---

## 5. Quy Trình 4 Cửa Chốt Cứng (KHÓA PHẠM VI — CẤM NHẢY CÓC)

1. **Cửa 1 · Chẩn đoán & Đề xuất Dạng Video:** Đọc yêu cầu / quét video thô -> chốt Dạng (`D1–D4`) + chỉ thẳng lỗi cần cắt/sửa.
2. **Cửa 2 · Bảng Chọn Từng Shot (Shot-by-Shot Selector):** Xuất bảng đầy đủ từng shot gồm: *Mốc · Lời nói · Phụ đề · Bố cục đề xuất (`L1–L5`) + Lý do · Phương án thay thế* -> **Chờ Võ Hằng duyệt chọn từng shot.**
3. **Cửa 3 · Cổng Duyệt Bảng Ảnh (Contact Sheet):** Biên dịch bản xem thử đúng theo bảng shot đã chọn -> chụp bảng ảnh tất cả các shot + kiểm định `0` lỗi -> **BẮT BUỘC DỪNG CHỜ VÕ HẰNG GÕ CHỐT.** *(Tuyệt đối không tự ý render MP4 khi Võ Hằng mới đang góp ý chỉnh sửa).*
4. **Cửa 4 · Xuất MP4 Full HD, Kiểm Định & Đồng Bộ:** Render MP4 -> kiểm tra `ffprobe` + `volumedetect` + giải mã ảnh kiểm chứng -> ghi `CHANGES.log` -> đẩy GitHub -> hỏi tải Google Drive.
