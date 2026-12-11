# Tập 4 (Hybrid Có Mặt Thật): Dashboard Tài Chính Gia Đình Tự Động Cập Nhật

## 1. Kịch bản quay mặt (~215 từ · ~75–80 giây · Nối mạch từ Tập 3)
> **Mẹo quay tự nhiên:** Mỉm cười nhẹ ở 3 giây đầu khi mở lời *"Mình làm kế toán..."*, nói từng câu ngắn như trò chuyện với bạn ngồi đối diện, nghỉ nửa giây giữa các dòng để cắt gọn sạch.

### Hồi 1 — Sự thật cá nhân & Cái nhìn lớn (`0 – 15s` · Toàn màn hình Ảnh 1)
- Mình làm kế toán, nên thực ra mình không mệt chuyện tính toán hay cộng trừ.
- Cái làm mình mệt nhất là ghi chép cả tháng, nhưng mở bảng ra toàn chữ với số, không nhìn thấy bức tranh toàn cảnh.
- Soi ví xem có lệch vài chục nghìn chỉ là cái nhìn bé.
- Cái nhìn lớn hơn là 1 năm, 3 năm, 5 năm nữa gia đình tích lũy được bao nhiêu, hay đang bị mấy khoản tủn mủn hằng ngày làm vụn vặt hết.

### Hồi 2 — Bước ngoặt tư duy & Show Dashboard thật (`15 – 36s` · Chia đôi Xanh Rừng Sâu + Dashboard thật)
- Nên sau khi làm xong chiếc App nhập 3 giây ở video trước, mình nhờ AI dựng thêm luôn một màn hình Dashboard tổng quan.
- Mỗi lần mình nhập một khoản thu chi, bảng này tự cập nhật ngay 3 thứ quan trọng nhất:
- Dòng tiền vào ra và đối chiếu khớp tiền, tỷ lệ tích lũy so với kế hoạch năm, và các khoản đầu tư đang nằm ở đâu.
- Mở lên nhìn đúng 5 giây là đủ dữ kiện để quyết định tài chính cho cả gia đình.

### Hồi 3 — Chỉ nhanh cách làm (`36 – 60s` · Chia đôi Xanh Rừng Sâu + Ảnh thật + Zoom)
- Cách làm vẫn y hệt, bạn không cần biết viết công thức phức tạp.
- Bạn chỉ cần chụp ảnh dòng tiêu đề bảng Nhật Ký Chung sẵn có, dán vào ChatGPT rồi nói rõ 3 chỉ số bạn muốn nhìn nhất.
- ChatGPT sẽ trả ra trọn bộ 1 file Apps Script, bạn dán vào rồi bấm Chạy, máy tự dựng sẵn cả bảng Dashboard lẫn biểu đồ luôn.
- Lỡ có báo lỗi đỏ, cứ chụp ảnh lỗi dán lại vào ChatGPT là sửa xong ngay.

### Hồi 4 — Đúc kết thật & Dẫn xuống bình luận (`60 – 78s` · Toàn màn hình Ảnh 1 -> Chữ ký Mẫu 2A)
- Ghi chép chi tiêu không phải để soi mình tiêu mất bao nhiêu, mà để nhìn rõ con đường tích lũy dài hạn của gia đình.
- Khi nhìn được toàn cảnh rồi, mình bớt lo chuyện vụn vặt và ra quyết định nhẹ đầu hơn rất nhiều.
- Câu lệnh mẫu dựng Dashboard mình ghim sẵn dưới bình luận, bạn lấy về thử trên bảng của mình, vướng chỗ nào nhắn mình gỡ cho nhé.

---

## 2. Bình luận ghim sẵn (Câu lệnh mẫu dựng Dashboard 3 tầng giảm ma sát)
```text
Cách dùng: Chụp ảnh dòng tiêu đề sheet Nhật Ký Chung của bạn dán kèm vào ChatGPT cùng đoạn lệnh này:

Mình đã có sẵn file Google Sheet gồm sheet nhập liệu chính [ghi tên sheet của bạn, ví dụ: 01 NKC hoặc Nhật Ký Chung] (ảnh đính kèm là các cột của mình).

Hãy đọc đúng tên sheet và vị trí cột trong ảnh, rồi viết giúp mình 1 file Google Apps Script duy nhất (hàm taoDashboardTaiChinh) để tự động dựng 1 sheet "Dashboard" tối giản, dễ nhìn trên 1 màn hình:
1. Tầng 1 (4 thẻ chỉ số tháng đang chọn): Tổng Thu, Tổng Chi thực, Tỷ lệ Tích lũy + Đầu tư (% thu nhập), và Chênh lệch đối chiếu sổ (0 đ là khớp).
2. Tầng 2 (2 biểu đồ tự động): Biểu đồ tròn "Dòng tiền tháng này đi về đâu" và Biểu đồ cột + đường "Đà tích lũy hàng tháng so với Mục tiêu tháng".
3. Tầng 3 (Phân bổ tài sản & Dự kiến 3 năm): Tổng hợp tiền đang nằm ở Tiết kiệm, Vàng, Đầu tư và dự phóng mức tích lũy 3 năm theo tốc độ trung bình.
4. Toàn bộ số liệu dùng công thức động SUMIFS đọc từ sheet nhập liệu của mình để cứ thêm dòng mới là Dashboard tự cập nhật. Lưu ý: Google Sheet của mình đang dùng Tiếng Việt nên tự kiểm tra locale để dùng dấu chấm phẩy (;) trong công thức và định dạng ô Tháng là văn bản ("@") để không bị lỗi #ERROR!. Chỉ xuất trọn bộ code sạch để mình dán 1 lần và bấm Chạy.
```
