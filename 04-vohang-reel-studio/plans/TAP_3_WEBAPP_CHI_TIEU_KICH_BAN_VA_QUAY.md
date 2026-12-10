# Tập 3 (Hybrid Có Mặt Thật — Bản Chuẩn Tư Duy Đạo Diễn Maz): Biến Google Sheet Thành Web App

- **Case thật của Võ Hằng:** Dân kế toán mê Google Sheet (có sẵn sổ Nhật Ký Chung `NKC` + tab `BaoCao`), nhưng từng bỏ cuộc mấy lần khi ghi chi tiêu trên điện thoại -> nhờ AI nối 1 đoạn Apps Script sinh ra Web App đặt ngoài màn hình điện thoại, bấm 3 giây số tự chảy vào `NKC` rồi nhảy lên `BaoCao`.
- **Link Web App đã test sống (`0` lỗi):** `https://script.google.com/macros/s/AKfycbw9NyRSVy_ScIlinTpmeeT7cwLYVViK6CDreWh3EjDpqqBVhf7l25EkNkLfHsYJKPCj4A/exec`
- **Link Google Sheet demo:** `https://docs.google.com/spreadsheets/d/1Tl-EKmfuir-NB-Yp1jUyi-etJpmWgsIX8YeXwCyXpgk/edit?gid=0#gid=0`
- **Mã nguồn 1 file duy nhất (không cần tạo file `index.html` phụ):** `so_chi_tieu_webapp.gs`

---

## 1. Kịch bản chuẩn có tính người (14 câu chia nhịp thở · ~65–70 giây)

### Nhịp 1 — Mở bài bằng sự thật của chính mình (Mặt thật toàn màn hình · 0–10s)
1. Mình làm kế toán nên rất mê dùng Google Sheet cho mọi việc.
2. Nhưng có một thứ mình từng bỏ cuộc mấy lần: đó là ghi chi tiêu trên điện thoại.
3. Mở lên chữ bé xíu, phóng to thu nhỏ, lỡ chạm nhầm một ô là hỏng cả công thức báo cáo.

### Nhịp 2 — Bước ngoặt tư duy của Võ Hằng (Mặt thật + Sơ đồ `App -> NKC -> Báo Cáo` · 10–25s)
4. Sau mình không cố ép bản thân mở Sheet nhập tay nữa — nhưng cũng không bỏ bảng cũ.
5. File của mình có sẵn sổ Nhật Ký Chung với tab Báo Cáo chạy rất mượt rồi.
6. Mình chỉ nhờ AI nối thêm một đoạn Apps Script, tạo ra một cái App nhỏ đặt ngay màn hình điện thoại.
7. Giờ mua gì bấm ba giây là xong — số tự chảy vào Nhật Ký Chung rồi nhảy lên Báo Cáo luôn.

### Nhịp 3 — Kể cách làm như chỉ cho bạn ngồi cạnh (Chia đôi: Màn hình thật trên + Mặt PiP dưới · 25–48s)
8. Cách làm nhẹ lắm, bạn không cần biết một chữ code nào.
9. Cứ đưa tên mấy cột trong bảng cho ChatGPT viết giúp một đoạn mã Web App.
10. Xong mở Tiện ích mở rộng, dán vào Apps Script rồi bấm Triển khai dạng Ứng dụng web.
11. Nhớ chọn Chỉ mình tôi cho riêng tư — lỡ báo lỗi đỏ cứ chụp ảnh dán ngược ChatGPT nhờ sửa là xong.

### Nhịp 4 — Triết lý sống thật & Kéo phễu nhóm (Mặt thật toàn màn hình -> Chân ký · 48–65s)
12. Mình nhận ra nhiều khi mình bỏ cuộc không phải vì lười, mà vì cách ghi chép cũ quá rườm rà.
13. Ghi lại mà nhẹ như nhắn một cái tin thì tự nhiên mình duy trì được mỗi ngày.
14. Câu lệnh mẫu mình ghim dưới bình luận — bạn lấy về thử cho bảng của mình, vướng đâu nhắn vào nhóm mình gỡ cùng nhé.

---

## 2. Bản tóm tắt 4 gạch đầu dòng (Nói tự nhiên không cần học thuộc)
1. **Sự thật cá nhân:** Mình làm kế toán rất mê Google Sheet, nhưng từng bỏ cuộc mấy lần khi ghi chi tiêu trên điện thoại vì chữ bé, dễ chạm nhầm hỏng công thức.
2. **Tư duy giải quyết:** Không ép mở Sheet nhập tay nhưng vẫn giữ bảng cũ (`NKC` + `Báo Cáo`) -> nhờ AI nối Apps Script thành 1 Web App đặt ngoài màn hình điện thoại, bấm 3 giây số tự chảy vào `NKC` & lên `Báo Cáo`.
3. **Cách làm nhẹ nhàng:** Không cần biết code -> đưa tên cột cho ChatGPT lấy mã -> mở Tiện ích mở rộng -> Apps Script dán vào -> Triển khai Ứng dụng web (chọn *Chỉ mình tôi*; lỗi đỏ chụp ảnh dán lại ChatGPT sửa).
4. **Triết lý & Phễu:** Hay bỏ cuộc không phải vì lười mà vì cách cũ rườm rà; nhẹ như nhắn tin mới duy trì được mỗi ngày. Câu lệnh mẫu & nhóm gỡ lỗi ghim dưới bình luận.

## 3. Cách quay nhẹ đầu
- **CapCut Máy nhắc chữ:** Dán 14 câu vào, kéo khung chữ sát mắt camera trước, quay dọc 9:16.
- **Nói tự nhiên:** Nói từng câu một, dừng 1 giây nhìn câu tiếp, vấp thì dừng 1 giây nói lại câu đó (không tắt máy quay). AI tự cắt khoảng nghỉ và khớp phụ đề theo đúng lời thật bạn nói.
