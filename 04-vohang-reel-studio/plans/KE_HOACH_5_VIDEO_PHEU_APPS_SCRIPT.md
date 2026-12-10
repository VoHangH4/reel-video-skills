# Kế Hoạch Chuỗi 5 Video Phễu & Khóa Nhỏ Google Apps Script (Võ Hằng · Mẹ Xanh Lá)

## 1. Dữ liệu khảo sát thực tế (26 người · 57 lượt chọn)
1. **18 phiếu (#1):** Muốn có hẳn 1 app nhỏ để quản lý riêng không cần vào Google Sheet.
2. **17 phiếu (#2):** Muốn có Dashboard nhìn tổng quan ngay.
3. **12 phiếu (#3):** Muốn tự động nhắc việc / gửi email tự động.
4. **10 phiếu (#4):** Muốn làm form nhập liệu tự động, khỏi gõ tay vào Sheet.

## 2. Lộ trình 5 video phễu miễn phí (Reels 60–75s)
- **Tập 1 (Đã xong):** Tự động nhắc việc qua Email từ Google Sheets *(12 phiếu)*.
- **Tập 2 (Đã xong · V2 71s):** Tự động dọn file cũ Drive định kỳ *(nỗi đau chung dễ kéo lượt Lưu)*.
- **Tập 3 (Đang triển khai · Hybrid có mặt thật đầu tiên):** **Biến Google Sheet sẵn có (NKC + Báo Cáo) thành Web App nhỏ nhập trên điện thoại** *(18 phiếu — #1 khảo sát)*.
- **Tập 4 (Hybrid có mặt thật):** **Dashboard tự động cập nhật từ dữ liệu thô** *(17 phiếu — #2 khảo sát)*.
- **Tập 5 (Hybrid có mặt thật · Chốt phễu):** **Chụp ảnh hóa đơn -> AI tự đọc điền vào Sheet** hoặc **Gộp nhiều file Sheet về 1 bảng tổng** -> kéo vào nhóm Zalo & mở đăng ký trước (pre-order) khóa nhỏ.

*(Các bài phụ như Gửi email hàng loạt duyệt từng dòng / Google Form đưa vào bài học trong khóa nhỏ để tránh trùng chủ đề trên phễu.)*

## 3. Cấu trúc Khóa nhỏ (Mini-course 5 bài thực chiến)
- **Bài 1:** Tư duy giao việc cho AI viết Apps Script + công thức tự gỡ 90% lỗi trong 10 giây.
- **Bài 2:** Tự động hóa nền tảng (Nhắc việc + Gửi email hàng loạt duyệt từng dòng + Gộp nhiều Sheet).
- **Bài 3:** Dựng Dashboard báo cáo tổng quan tự động cập nhật *(17 phiếu)*.
- **Bài 4:** Đóng gói thành Web App riêng mở trên điện thoại không cần vào Sheet *(18 phiếu)*.
- **Bài 5:** Thực hành áp dụng trên file thật của học viên + hỏi đáp gỡ lỗi.

## 4. Đặc tả khuôn dựng Hybrid 3 hồi (Học từ `@maztheanalsyt`, tông Nắng Mai Mẫu 1)
- **Tách riêng trình biên dịch `compile_reel_hybrid_maz.py`**, giữ nguyên 100% khuôn không lộ mặt `compile_reel_minimal_a.py`.
- **Hồi 1 (`0 – 3s`):** Mặt thật toàn màn hình 9:16, không chữ tiêu đề che mặt.
- **Hồi 2 (`3 – 12s`):** Mặt thật toàn màn hình + thẻ minh họa trắng bo góc trồi nhẹ nửa dưới + phụ đề viên thuốc nhỏ (3–6 từ, nhấn 1 từ khóa Vàng Mật `#D98A1A`).
- **Hồi 3 (`12s – hết`):** Chia đôi trên nền Nắng Mai Mẫu 1 (`#FFFDF7 -> #FAF1DC`):
  - Tiêu đề bước gọn màu Xanh Lá `#1E563F` ở trên cùng.
  - Ảnh minh họa / màn hình thao tác thật bo góc (~50% nửa trên), đổi nhịp `2,5 – 4s/lần`.
  - Thanh phụ đề Xanh Lá `#1A4D38` ở khe giữa.
  - Khung mặt thật PiP bo góc ở nửa dưới (~28%), tự ẩn tạm 2–4s khi cần zoom cận nút bấm.
- **Chốt cuối:** Chữ ký động Logo 1 + `VÕ HẰNG · MẸ XANH LÁ` + `ĐÃ LƯU` + chuông + icon Facebook/Zalo (0 slogan, 0% nhạc nền).
