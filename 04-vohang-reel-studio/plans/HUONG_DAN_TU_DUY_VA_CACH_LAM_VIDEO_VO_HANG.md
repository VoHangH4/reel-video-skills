# HƯỚNG DẪN TƯ DUY & CÁCH XÂY AGENT AI DỰNG VIDEO NGẮN CHO RIÊNG BẠN
*(Tối giản · Dễ hiểu · Ít lỗi nhất · Áp dụng cho Facebook Reels / TikTok / YouTube Shorts)*

---

## PHẦN 1 · TƯ DUY GỐC ĐỂ AGENT DỰNG VIDEO ÍT LỖI NHẤT

Sai lầm lớn nhất khi nhờ AI dựng video là **mỗi lần làm một tập mới lại giao việc từ đầu bằng một câu lệnh chung chung**. Làm vậy AI rất hay "sáng tạo quá đà": tập này đẹp, tập sau tự đổi phông chữ, lệch màu, che phụ đề hoặc cắt mất câu quan trọng.

Để Agent chạy ổn định và ít lỗi nhất, hãy **tách cứng làm 2 phần**:
1. **Phần Cố Định (File `SKILL.md` · Bộ não của Agent):** Chứa luật viết kịch bản, bảng màu nhận diện, vị trí phụ đề an toàn, chuỗi lọc âm thanh, và các chốt kiểm duyệt. *Chỉ cập nhật khi bạn muốn nâng cấp cả hệ thống.*
2. **Phần Thay Đổi Theo Từng Tập (Thư mục `output/tap-XX/`):** Chỉ chứa video quay thô, ảnh màn hình thật và lời thoại của riêng tập đó. *Mỗi tập mới chỉ nạp dữ liệu mới, cấm Agent tự ý sửa lan sang phần cố định.*

---

## PHẦN 2 · KIẾN TRÚC 5 MÔ-ĐUN CỦA 1 AGENT DỰNG VIDEO CHUẨN

### Mô-đun 1 · Luật viết kịch bản người thật (Loại bỏ văn mẫu AI)
- **Nguyên tắc:** Cấm Agent viết kịch bản ngay khi chưa hỏi bạn **2 - 3 câu ngắn về trải nghiệm thật** (nỗi mệt thật, lần từng làm sai, cách bạn tự giải quyết).
- **Cấm tuyệt đối:** Mở bài chung chung (*"Có bao giờ bạn..."*) và kiểu đọc giáo án khô khan (*"Bước 1... Bước 2... Bước 3..."*).
- *Ví dụ thực tế (cách Võ Hằng áp dụng):* Thay vì mở bài lý thuyết về tự động hóa, Agent hỏi chuyện cũ rồi mở thẳng bằng kỷ niệm thật *"Cách đây 1 năm mở lớp Notion gần 70 bạn, thêm tay vào Zalo xong bị góp ý thiếu chuyên nghiệp"* -> người xem cảm nhận rõ người thật ngay từ câu đầu.

### Mô-đun 2 · Checklist 30 giây trước khi bấm quay (Đính kèm cuối MỌI kịch bản)
- **Trang phục:** Chọn màu áo tương phản rõ với phông nền thương hiệu của bạn; tránh màu trùng nền hoặc màu trắng tinh dễ cháy sáng.
- **Góc máy & Ánh sáng:** Ngồi xuôi sáng (quay mặt ra cửa sổ/đèn dịu), giữ khoảng trống `15 - 20%` trên đỉnh đầu, dọn đồ màu gắt sau vai.
- **Cách đọc không sợ vấp:** Nói từng câu ngắn `10 - 15 chữ`, ngắt `1 giây` giữa các câu; câu nào vấp cứ đọc lại nguyên câu đó, không cần tắt máy quay lại từ đầu.
- *Ví dụ thực tế (Võ Hằng):* Vì chưa có phòng tường trống và dùng phông tách nền cửa sổ cây xanh, Agent tự nhắc mặc **đỏ đô / nâu đất / xanh navy trầm** và tránh **xanh lá / trắng tinh**.

### Mô-đun 3 · Cắt thô thông minh & Chốt kiểm định "0% lỗi vấp / 0% quay đầu"
1. Cho Agent tự gỡ băng (Whisper) lấy mốc thời gian **từng từ** trên file quay thô.
2. Giữ đúng **1 lượt đọc mượt nhất** cho mỗi câu, cắt sát mọi khoảng im lặng `> 0.25 giây` để rút gọn nhịp video về **`40 - 60 giây`**.
3. **Chốt kiểm định bắt buộc trước khi dựng hình:** Xuất file âm thanh cắt thô để nghe lại (bắt lỗi lặp từ/nói vấp bị AI nuốt) và xuất bảng ảnh nhỏ từng `0.5 giây` để chắc chắn **0% khung bị quay đầu hoặc liếc kịch bản**.

### Mô-đun 4 · Khóa Nhận Diện `60 - 30 - 10`, 4 Lớp Bật View & Lọc Giọng Nét
- **Khóa hệ màu `60 - 30 - 10`** để người xem lướt bảng tin nhận ra kênh của bạn trong 1 giây:
  - `60%` Màu nền dịu mắt · `30%` Màu chủ đạo (tiêu đề, phụ đề, logo) · `10%` Màu nhấn (từ khóa, trang phục, điểm chú ý).
  - *Ví dụ thực tế (Võ Hằng):* `60%` nền giấy màu nước xanh xô thơm + phông cửa sổ cây xanh · `30%` xanh rêu đậm `#1B3B2B` · `10%` đỏ đô & nét nhấn vàng bơ nhạt `#EFE3B4`.
- **4 lớp hậu kỳ giữ chân người xem:**
  1. **Cold Open (`0 - 5 giây đầu`):** Đưa ngay kết quả chạy thật lên đầu video và **khớp 1-1 đúng câu thoại nói về kết quả đó** (tránh lệch hình với tiếng).
  2. **Đổi góc hình mỗi `3 - 5 giây`:** Luân phiên giữa màn hình thật toàn khung -> mặt thật zoom nhẹ -> chia khung màn hình thật & mặt nhỏ.
  3. **Phụ đề an toàn:** Đẩy phụ đề cao hơn đáy ít nhất `1/4` chiều cao khung dọc để không bị giao diện Facebook Reels / TikTok che chữ.
  4. **Thẻ mở rộng đối tượng & CTA nhẹ:** Chèn 1 thanh thẻ gọn chỉ rõ nhóm người dùng được và 1 thẻ kêu gọi lưu/bình luận từ khóa ở 3 giây cuối (không nhắc giá tiền trực tiếp trên Reels).
- **Lọc giọng rõ chữ:** Nếu làm video ít hoặc **0% nhạc nền**, bắt buộc cài sẵn chuỗi lọc ồn nền + giảm vang phòng + đẩy nhẹ dải rõ phụ âm (`~3.2kHz`) + chuẩn hóa âm lượng `-16 LUFS`.

### Mô-đun 5 · Cổng Xem Thử Giá Rẻ (Preview Gate) & Vòng Lặp Cải Tiến (PDCA)
- **Cổng xem thử 10 giây (Cấm xuất MP4 ngay):** Bắt buộc xuất **bảng 6 - 8 ảnh tĩnh (contact sheet)** đại diện các cảnh chính kèm **bảng toàn bộ phụ đề theo mốc giây** để mắt người duyệt trước rồi mới bấm xuất MP4.
- **Vòng lặp đo view sau 48 giờ:** Đọc lại số liệu view/bình luận sau 48h -> sửa đúng điểm nghẽn -> cập nhật thẳng thành luật mới vào `SKILL.md`.

---

## PHẦN 3 · 3 QUY TẮC "KHÓA TAY AI" ĐỂ KHÔNG HỎNG HỆ THỐNG CŨ

1. **Đọc & báo kế hoạch trước khi sửa** file nền tảng/skill đang chạy ổn.
2. **Khoanh vùng cứng:** Chỉ thao tác trong thư mục tập mới, giữ nguyên 100% file khuôn cũ.
3. **Luôn giữ đường lùi:** Lưu bản thử mới thành `_v2` thay vì ghi đè bản gốc.

---

## PHẦN 4 · CÁCH BẮT ĐẦU NHANH TỪ VIDEO MẪU (CHO NGƯỜI CHƯA CÓ SKILL)

1. **Bước 1 · Chọn 1 - 2 video mẫu bạn thích nhất:** Tải video mẫu về (hoặc chụp nhanh 4 - 5 ảnh màn hình các cảnh chính: cảnh mở đầu, cảnh mặt người nói, cảnh chia đôi màn hình, cảnh kết).
2. **Bước 2 · Chỉ lấy "khung xương", không sao chép "lớp áo":** Nhờ AI phân tích từ video mẫu đúng 4 yếu tố kỹ thuật: *tỷ lệ chia khung hình, vị trí đặt chữ & phụ đề, nhịp đổi góc mấy giây/lần, cách tạo điểm nhấn*. Còn toàn bộ **màu sắc 60-30-10, phông nền, giọng kể chuyện thật** phải thay sang bản sắc của chính bạn.
   - *Ví dụ thực tế:* Võ Hằng học khung bố cục chia 3 tầng rõ chữ (Màn hình trên · Phụ đề giữa · Mặt nhỏ dưới) từ 1 kênh phân tích dữ liệu, nhưng đổi toàn bộ sang nền Giấy Màu Nước 2 + xanh rêu đậm + câu chuyện kế toán thật của mình.
3. **Bước 3 · Đóng gói ngay thành file `SKILL.md` cố định:** Dùng mẫu câu lệnh ở Phần 5 (đính kèm luôn file/ảnh video mẫu vào) để AI tạo ra bộ khuôn dùng bền cho mọi tập về sau.

---

## PHẦN 5 · MẪU KHỞI TẠO AGENT DỰNG VIDEO CHO RIÊNG BẠN (COPY ĐIỀN `[...]`)

```text
Mình gửi kèm [video mẫu / 4-5 ảnh chụp màn hình video mẫu] mà mình thích cách bố cục và nhịp dựng.
Hãy phân tích khung bố cục, tỷ lệ chữ/phụ đề và nhịp đổi cảnh của mẫu này, sau đó đóng gói thành 1 file SKILL.md cho Agent dựng video ngắn (9:16, 45-60 giây) theo đúng bản sắc RIÊNG của mình (KHÔNG sao chép màu sắc hay nội dung của kênh mẫu):

- Ngành nghề & Đối tượng khán giả: [Điền ngành của bạn, ví dụ: Kế toán / Giáo viên / Bán hàng...]
- Phong cách giọng nói: [Gần gũi, nói chuyện trực tiếp, xưng "mình", không văn mẫu AI]
- Hệ màu 60-30-10 của riêng mình:
  + 60% Nền: [Ví dụ: Giấy kem sáng / Xám nhạt tối giản...]
  + 30% Chủ đạo (phụ đề, tiêu đề): [Ví dụ: Xanh navy / Xanh rêu đậm...]
  + 10% Điểm nhấn & màu áo gợi ý khi quay: [Ví dụ: Đỏ đô / Vàng mù tạt...]
- Âm thanh: [0% nhạc nền chỉ giọng lọc nét -16 LUFS / hoặc nhạc nền nhẹ -26 dB]
- Bắt buộc cài đủ 4 chốt kỷ luật:
  1. Hỏi 2-3 câu chuyện thật trước khi viết kịch bản; đính kèm Checklist 30s trước khi quay (trang phục, ánh sáng, âm thanh) ở cuối mỗi kịch bản.
  2. Luôn dùng Cold Open (đưa kết quả lên 0-5s đầu khớp 1-1 hình và tiếng), đẩy phụ đề cao >= 1/4 màn hình, che sạch thông tin cá nhân trên màn hình thật.
  3. Bắt buộc xuất bảng 6 ảnh xem thử + toàn bộ phụ đề để mình duyệt trước khi xuất MP4.
  4. Sau khi mình báo kết quả view/bình luận sau 48h, đề xuất nâng cấp và cập nhật ngược vào SKILL.md (không tự ý sửa lan file đang chạy ổn).
```
