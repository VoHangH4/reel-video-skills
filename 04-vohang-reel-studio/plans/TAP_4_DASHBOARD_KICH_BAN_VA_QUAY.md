# Tập 4 (Hybrid Có Mặt Thật): Dashboard Tài Chính Gia Đình Tự Động Cập Nhật

## 1. Kịch bản quay mặt (Văn nói đời thường · ~205 từ · ~72 giây · Nối mạch từ Tập 3)
> **Mẹo quay tự nhiên:** Mỉm cười nhẹ ở câu đầu, nói chậm rãi như đang kể với bạn ngồi cạnh, nghỉ nửa giây giữa các dòng để cắt gọn sạch.

### Hồi 1 (`0 – 15s` · Toàn màn hình Ảnh 1)
- Mình làm kế toán nên thật ra cộng trừ tính toán không làm mình mệt.
- Cái mệt là ghi chép cả tháng trời, mà cuối cùng vẫn không biết tiền nhà mình đang đi đâu, tích lũy được bao nhiêu.
- Soi xem ví có lệch vài chục nghìn chỉ là chuyện nhỏ thôi.
- Cái mình cần nhìn là 1 năm, 3 năm, 5 năm nữa nhà mình gom được bao nhiêu, đừng để mấy khoản lặt vặt hằng ngày ăn hết.

### Hồi 2 (`15 – 34s` · Chia đôi Xanh Rừng Sâu + Dashboard thật)
- Nên làm xong cái App nhập 3 giây ở video trước, mình nhờ AI dựng thêm luôn một màn hình Dashboard.
- Cứ nhập một khoản thu chi là trên này tự nhảy hết: tiền vào ra có khớp sổ không, tháng này dư được bao nhiêu, rồi tiết kiệm hay đầu tư đang nằm ở đâu.
- Mở ra liếc mấy giây là biết ngay tháng này có đang tiêu lố không để còn chỉnh.

### Hồi 3 (`34 – 56s` · Chia đôi Xanh Rừng Sâu + Ảnh thật + Zoom)
- Cách làm cũng chẳng cần biết code hay công thức gì đâu.
- Bạn chụp ảnh mấy cái cột trong bảng Nhật Ký Chung sẵn có, dán vào ChatGPT rồi bảo nó dựng cho cái Dashboard theo đúng mấy số bạn muốn xem.
- Nó trả code về, bạn dán vào Apps Script bấm Chạy là máy tự vẽ luôn cả bảng lẫn biểu đồ.
- Lỡ chạy bị lỗi đỏ thì cứ chụp ảnh lỗi dán lại cho ChatGPT, nó sửa cho tới lúc xong.

### Hồi 4 (`56 – 72s` · Toàn màn hình Ảnh 1 -> Chữ ký Mẫu 2A)
- Mình thấy ghi chi tiêu không phải để tiếc từng đồng, mà để nhìn rõ nhà mình đang đi tới đâu.
- Nhìn rõ rồi thì bớt lo mấy chuyện lặt vặt, nhẹ đầu hẳn.
- Câu lệnh mẫu mình để dưới comment cho bạn thử, vướng chỗ nào cứ nhắn mình nhé.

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
