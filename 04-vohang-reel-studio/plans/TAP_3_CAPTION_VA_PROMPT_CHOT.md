# Nội Dung Đăng Facebook Reels - Tập 3 (Web App Nhập Chi Tiêu 3 Giây Từ Google Sheet Sẵn Có)

## Caption ngắn gọn (chuẩn Reels)
Làm kế toán quen dùng Google Sheet, nhưng ghi chi tiêu trên điện thoại mình từng bỏ cuộc mấy lần: chữ bé xíu, chạm nhầm là hỏng công thức Báo cáo.

Mình không bỏ bảng cũ, chỉ nhờ AI viết 1 file Apps Script gắn thêm chiếc App nhỏ trên điện thoại. Giờ mua gì nhập 3 giây như gửi tin nhắn là tự nhảy thẳng vào Nhật Ký Chung & Báo Cáo luôn.

Câu lệnh mẫu mình ghim ngay dưới bình luận. Bạn chụp thêm ảnh dòng tiêu đề bảng Sheet của mình gửi kèm cho ChatGPT là AI viết khớp đúng từng cột luôn, vướng bước nào cứ nhắn mình gỡ cho nhé.

#vohangmexanhla #googleappsscript #quanlychitieu #ungdungAI #donhethongso

---

## Bình luận ghim sẵn (Câu lệnh mẫu giảm ma sát — khớp mọi bảng Google Sheet có sẵn)
> **Cách dùng (10 giây):** Bạn chụp màn hình dòng tiêu đề của sheet **Nhật Ký Chung** (và sheet **Danh mục** nếu có) trong file Google Sheet của bạn -> **dán ảnh đó vào ChatGPT kèm đoạn lệnh dưới đây**:

```text
Mình đã có sẵn file Google Sheet quản lý thu chi gia đình (ảnh đính kèm là cấu trúc các cột của mình):
- Sheet nhập liệu chính: [ghi tên sheet của bạn, ví dụ: 01 NKC hoặc Nhật Ký Chung]
- Sheet danh mục chọn (nếu có): [ví dụ: 06 DANH MỤC, hoặc bỏ trống nếu không có]
- Sheet báo cáo tự tổng hợp bằng công thức: [ví dụ: 02 THU CHI hoặc Báo Cáo]

Hãy đọc kỹ đúng tên sheet, vị trí cột và dòng bắt đầu có dữ liệu trong ảnh, rồi viết giúp mình TRỌN BỘ 1 file Google Apps Script duy nhất (Mã.gs, gộp luôn giao diện HTML bên trong bằng HtmlService) để tạo một Web App nhỏ dùng trên điện thoại:
1. Giao diện tối giản, chữ to dễ bấm bằng 1 tay trên điện thoại, mặc định sẵn ngày hôm nay (GMT+7).
2. Các ô chọn (Loại giao dịch, Tài khoản/Ví, Danh mục...) lấy đúng theo danh sách trong sheet của mình để không bị sai chữ khi Báo cáo chạy công thức SUMIFS.
3. Khi bấm "Lưu", tìm đúng dòng trống tiếp theo và CHỈ ghi dữ liệu vào các cột nhập tay — TUYỆT ĐỐI KHÔNG ghi đè lên các cột đang có sẵn công thức tự động (như cột Tháng).
4. Sau khi lưu xong báo "Đã lưu" và hiển thị 5 giao dịch gần nhất ngay bên dưới.
5. Chỉ xuất trọn bộ 1 file code sạch để mình copy dán 1 lần vào Tiện ích mở rộng -> Apps Script -> Triển khai dạng Ứng dụng web (Chỉ mình tôi). Nếu có dòng nào cần mình kiểm tra trước khi chạy thì ghi chú ngắn gọn bên dưới.
```
