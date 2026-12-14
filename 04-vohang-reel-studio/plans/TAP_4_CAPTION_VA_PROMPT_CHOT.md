# Nội Dung Đăng Facebook Reels · Tập 4 (Dashboard Tài Chính Gia Đình Tự Động Cập Nhật)

## Caption ngắn gọn (chuẩn Reels)
Mình làm kế toán nên cộng trừ tính toán không làm mình mệt. Cái mệt là ghi chép cả tháng trời mà cuối cùng vẫn không biết dòng tiền nhà mình đang đi đâu, 1 năm · 3 năm · 5 năm nữa tích lũy được bao nhiêu.

Làm xong cái App nhập 3 giây ở video trước, mình nhờ AI dựng thêm luôn một màn hình Dashboard tổng hợp nối thẳng vào bảng Nhật Ký Chung. Cứ nhập một khoản thu chi là tự nhảy số khớp sổ, mức tiết kiệm và biểu đồ dòng tiền. Mở ra nhìn mấy giây là biết tháng này có đang tiêu lố không để còn chỉnh.

Câu lệnh mẫu mình ghim sẵn dưới bình luận. Bạn chụp ảnh các cột trong bảng Nhật Ký Chung của mình dán kèm vào ChatGPT là AI viết khớp đúng bảng luôn, vướng chỗ nào cứ nhắn mình nhé.

#vohangmexanhla #googleappsscript #dashboardtaichinh #quanlychitieu #ungdungAI #donhethongso

---

## Bình luận ghim sẵn (Câu lệnh mẫu dựng Dashboard 3 tầng · Chuẩn Google Sheet Tiếng Việt)
> **Cách dùng (10 giây):** Bạn chụp ảnh dòng tiêu đề của sheet **Nhật Ký Chung** trong file Google Sheet của bạn -> **dán ảnh đó vào ChatGPT kèm đoạn lệnh dưới đây**:

```text
Mình đã có sẵn file Google Sheet gồm sheet nhập liệu chính [ghi tên sheet của bạn, ví dụ: 01 NKC hoặc Nhật Ký Chung] (ảnh đính kèm là các cột của mình).

Hãy đọc đúng tên sheet và vị trí cột trong ảnh, rồi viết giúp mình 1 file Google Apps Script duy nhất (hàm taoDashboardTaiChinh) để tự động dựng 1 sheet "Dashboard" tối giản, dễ nhìn trên 1 màn hình:
1. Tầng 1 (4 thẻ chỉ số tháng đang chọn): Tổng Thu, Tổng Chi thực, Tỷ lệ Tích lũy + Đầu tư (% thu nhập), và Chênh lệch đối chiếu sổ (0 đ là khớp).
2. Tầng 2 (2 biểu đồ tự động): Biểu đồ tròn "Dòng tiền tháng này đi về đâu" và Biểu đồ cột + đường "Đà tích lũy hàng tháng so với Mục tiêu tháng".
3. Tầng 3 (Phân bổ tài sản & Dự kiến 3 năm): Tổng hợp tiền đang nằm ở Tiết kiệm, Vàng, Đầu tư và dự phóng mức tích lũy 3 năm theo tốc độ trung bình.
4. Toàn bộ số liệu dùng công thức động SUMIFS đọc từ sheet nhập liệu của mình để cứ thêm dòng mới là Dashboard tự cập nhật. Lưu ý: Google Sheet của mình đang dùng Tiếng Việt nên tự kiểm tra locale để dùng dấu chấm phẩy (;) trong công thức và định dạng ô Tháng là văn bản ("@") để không bị lỗi #ERROR!. Chỉ xuất trọn bộ code sạch để mình dán 1 lần vào Tiện ích mở rộng -> Apps Script rồi bấm Lưu và Chạy.
```
