# Tập 3 (Hybrid Có Mặt Thật): Biến Google Sheet Thành Web App Nhập Trên Điện Thoại

- **Case thật của Võ Hằng:** Từ bảng Google Sheet sẵn có (sổ Nhật Ký Chung `NKC` + tab `BaoCao`) -> nhờ AI nối 1 đoạn Apps Script -> sinh ra Web App nhỏ mở trên điện thoại, nhập 3 giây tự nhảy vào `NKC` và tự lên `BaoCao`.
- **Link Web App đã test sống (`0` lỗi):** `https://script.google.com/macros/s/AKfycbw9NyRSVy_ScIlinTpmeeT7cwLYVViK6CDreWh3EjDpqqBVhf7l25EkNkLfHsYJKPCj4A/exec`
- **Link Google Sheet demo:** `https://docs.google.com/spreadsheets/d/1Tl-EKmfuir-NB-Yp1jUyi-etJpmWgsIX8YeXwCyXpgk/edit?gid=0#gid=0`
- **Mã nguồn 1 file duy nhất (không cần tạo file `index.html` phụ):** `so_chi_tieu_webapp.gs`

---

## 1. Kịch bản đầy đủ (212 từ · ~65 giây · 13 câu chia nhịp thở)

### Nhịp 1: Nỗi đau đời thật (Mặt thật toàn màn hình -> giây thứ 3 trồi thẻ minh họa)
1. Đi chợ hay mua đồ cho con xong, mở Google Sheet trên điện thoại lên ghi là thấy ngán ngay.
2. Chữ bé xíu, cứ phải phóng to thu nhỏ, lỡ chạm nhầm là hỏng công thức.
3. Rắc rối quá nên thôi để tối ghi — xong tối lại quên sạch.

### Nhịp 2: Case thật của Võ Hằng (Mặt thật + Sơ đồ App -> NKC -> Báo Cáo)
4. Bảng Sheet của mình có sẵn sổ Nhật Ký Chung và tab Báo Cáo rồi.
5. Mình nhờ AI nối thêm một đoạn Apps Script, sinh ngay ra một cái App nhỏ dùng trên điện thoại.
6. Cứ nhập ở App là tự nhảy vào Nhật Ký Chung rồi tự lên Báo Cáo luôn.

### Nhịp 3: 3 việc gọn (Chia đôi: Màn hình thật nửa trên + Mặt PiP nửa dưới)
7. Gọn đúng ba việc, không cần biết code.
8. Một: Nhờ ChatGPT viết một đoạn mã Web App theo đúng các cột trong bảng của bạn.
9. Hai: Vào Tiện ích mở rộng, mở Apps Script, dán đoạn mã vào rồi bấm Lưu.
10. Lỡ báo lỗi đỏ cứ chụp ảnh dán lại ChatGPT nhờ sửa là xong.
11. Ba: Bấm Triển khai, chọn Ứng dụng web, để Chỉ mình tôi rồi lấy đường link lưu ra màn hình điện thoại.

### Nhịp 4: Chốt tư duy & Kéo phễu nhóm (Mặt thật toàn màn hình -> Chân ký)
12. Ghi chép mà nhẹ như nhắn một cái tin thì mới duy trì đều đặn mỗi ngày được.
13. Câu lệnh mẫu và nhóm nhận file thực hành mình ghim sẵn dưới bình luận — bạn lấy về thử ngay nhé.

---

## 2. Bản tóm tắt 4 gạch đầu dòng (Cho người ngại học thuộc)
1. **Nỗi đau:** Mở Google Sheet trên điện thoại ghi chi tiêu chữ bé xíu, dễ chạm nhầm hỏng công thức -> ngại nên quên.
2. **Cách của mình:** Bảng Sheet có sẵn Nhật Ký Chung + Báo Cáo -> nhờ AI nối Apps Script -> ra Web App trên điện thoại, nhập phát tự nhảy vào NKC & lên Báo Cáo.
3. **3 việc:** (1) Nhờ ChatGPT viết 1 đoạn mã theo cột của bảng -> (2) Vào Tiện ích mở rộng -> Apps Script dán Lưu (lỗi đỏ chụp ảnh dán lại ChatGPT sửa) -> (3) Bấm Triển khai -> Ứng dụng web -> Chỉ mình tôi -> lấy link lưu ra màn hình điện thoại.
4. **Chốt:** Ghi chép nhẹ như nhắn tin mới duy trì được mỗi ngày. Câu lệnh mẫu và nhóm nhận file ghim dưới bình luận.

## 3. Cách quay nhẹ đầu (2 lựa chọn)
- **Cách 1 (Teleprompter):** Mở app CapCut -> Máy nhắc chữ -> dán 13 câu -> kéo khung chữ sát mắt camera trước -> bấm quay dọc 9:16.
- **Cách 2 (Nói tự nhiên theo 4 ý):** Nói xong 1 ý, dừng 1 giây nhìn ý tiếp rồi nói tiếp (vấp thì dừng 1 giây nói lại câu đó, không tắt máy quay). Khi dựng, AI tự cắt khoảng nghỉ + câu vấp và khớp phụ đề theo đúng lời thật bạn nói.
