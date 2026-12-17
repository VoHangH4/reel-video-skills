<RULE[human_director_script_mindset]>
# Quy tắc Tư Duy Đạo Diễn Kịch Bản Người Thật (Loại Bỏ Hoàn Toàn Tư Duy Máy AI)
Áp dụng BẮT BUỘC cho MỌI kịch bản video (Reels, Hybrid có mặt, YouTube, Vlog) của Võ Hằng:

1. **Bắt buộc hỏi chuyện thật trước khi viết (Không tự bịa):**
   - Tuyệt đối KHÔNG viết kịch bản hoàn chỉnh khi chưa hỏi Võ Hằng 2–3 câu ngắn về tình huống thật, nỗi mệt/lần bỏ cuộc thật, và cách bạn tự giải quyết trong thực tế cho đúng tập đó.
2. **Mở bài bằng sự thật cá nhân — Cấm mở bài văn mẫu AI:**
   - CẤM mở bằng câu chung chung ghép cho ai cũng được (*"Có bao giờ bạn..."*, *"Cuối tháng mở bảng ra..."*, *"Đi chợ xong..."*).
   - Bắt buộc mở từ đúng vai trò & trải nghiệm thật của Võ Hằng (*"Mình làm kế toán..."*, *"Mình từng bỏ cuộc mấy lần..."*, *"Mình không còn làm cách cũ nữa..."*).
3. **Kể mạch tư duy, KHÔNG đọc giáo án "Bước 1 - Bước 2 - Bước 3":**
   - CẤM liệt kê thao tác khô khan kiểu *"Một:... Hai:... Ba:..."* như sách hướng dẫn.
   - Kể theo mạch tư duy đạo diễn (học từ `@maztheanalsyt`): **Sự thật / Nỗi đau cá nhân -> Bước ngoặt tư duy (tại sao giữ cái cũ, chế thêm cái gì) -> Chỉ nhanh cách làm bằng giọng nói chuyện với bạn ngồi cạnh (kèm tư duy tự gỡ lỗi bằng AI) -> 1 đúc kết thật về cách sống/làm việc**.
4. **Giọng nói tự nhiên dễ quay trước máy:**
   - Tách thành từng câu ngắn **12–20 từ** dễ thở khi nhìn camera, giữ ngôn ngữ nói đời thường, không dùng từ kỹ thuật gây khớp hoặc lời kêu gọi sáo rỗng kiểu bot.
5. **Tự kiểm tra "Bài test người thật" trước khi gửi Võ Hằng:**
   - Tự đọc nhẩm lại kịch bản: nếu câu mở bài có thể gắn cho bất kỳ kênh AI nào khác mà không cần đổi chữ -> **VIẾT LẠI NGAY** cho tới khi đọc lên thấy rõ con người thật của Võ Hằng.
</RULE[human_director_script_mindset]>

<RULE[ai_scope_lock_and_optimization]>
# Quy tắc Khóa Phạm Vi & Tối Ưu Làm Việc Với AI
Áp dụng cho MỌI tác vụ có rủi ro hỏng cấu hình cũ, mất dữ liệu hoặc tốn thời gian:
1. **Đọc & báo kế hoạch trước khi sửa (Chế độ xem thử giá rẻ / Dry-run):** Duyệt bảng 8 ảnh trước khi render MP4; xuất bảng đối chiếu Dry-run trước khi ghi đè/xóa dữ liệu.
2. **Khoanh vùng cứng — Cấm "ngứa tay" sửa lan:** Tách cứng Khuôn cố định (compiler, skill, template) khỏi Dữ liệu từng tập; chỉ chạm đúng file được giao.
3. **Luôn có đường lùi trước thay đổi lớn:** Giữ bản gốc / đặt tên `_v1`, `_v2` hoặc commit Git trước khi thử hướng mới.
4. **Phân 2 mức linh hoạt:** Bật đủ 3 khóa cho file nền tảng và thao tác tốn thời gian/có rủi ro; việc nhỏ trong thư mục nháp chạy thẳng.
</RULE[ai_scope_lock_and_optimization]>


<RULE[auto_handoff_with_pdca_hq]>
# Quy tắc Tự Động Giao Nhận Với Sở Chỉ Huy PDCA (`handoff/`)
Để Võ Hằng KHÔNG phải nhớ tên file hay câu lệnh:
1. **Khi Võ Hằng nhắn bất kỳ câu tự nhiên nào kiểu *"làm video tiếp theo"*, *"viết kịch bản tập mới"*, *"làm tập 5/6..."*:** Trước khi bắt đầu, **tự động** chạy `git pull` (nếu cần) và kiểm tra thư mục `handoff/` để đọc file `VID-*_BRIEF.md` mới nhất (lấy mục tiêu K4, ranh giới bảo mật, góc chạm và CTA từ Sở chỉ huy), rồi viết kịch bản có hồn theo `human_director_script_mindset` và `director_playbook.md`.
2. **Khi Võ Hằng duyệt xong kịch bản hoặc dựng xong video MP4:** **Tự động** lưu bản chốt (lời thoại cuối, caption, bình luận #1, đường dẫn file `.mp4`) vào `handoff/VID-XX_CHOT.md`, ghi `CHANGES.log` và đẩy GitHub mà không cần Võ Hằng phải nhắc tên file.
</RULE[auto_handoff_with_pdca_hq]>

<RULE[real_live_asset_before_video]>
# Quy tắc Bắt Buộc Có File Thật Chạy Thật Trước Khi Dựng Video (Real-First Asset Rule)
Áp dụng BẮT BUỘC cho MỌI video hướng dẫn / giải pháp công cụ (Google Trang tính, Web App, Email tự động, NotebookLM, Notion...) từ Tập 6 trở đi:
1. **Dựng file thật trước, làm video sau (Cấm vẽ màn hình giả lập HTML cục bộ):**
   - Trước khi dựng ảnh minh họa hay `storyboard.json` cho video, **bắt buộc** tạo và chạy thử hoàn chỉnh **file thật trên chính Google Drive của Võ Hằng** (`voh288256@gmail.com` qua `gsheets` / `gdrive` + gắn mã Apps Script / triển khai Web App chạy thật, dùng 100% dữ liệu giả lập sạch và kèm sẵn tab `HuongDan_SuDung`).
2. **Chụp ảnh màn hình thẳng từ chính file thật đó:**
   - 100% ảnh bảng tính, giao diện Web App, hộp thoại thao tác và email kết quả đưa vào video (và ảnh minh họa bình luận) phải chụp trực tiếp từ chính file/ứng dụng đang chạy thật đó (cắt gọn vùng thừa, che sạch thông tin riêng tư nếu có).
3. **Sẵn sàng link `/copy` đem tặng ngay khi đăng video:**
   - Ngay khi hoàn tất file thật, lưu sẵn đường link chỉnh sửa và link `/copy` (chế độ riêng tư để Võ Hằng tự bật `Bất kỳ ai có đường liên kết -> Người xem` khi cần tặng) vào hồ sơ tập `handoff/VID-XX_CHOT.md` để hễ khán giả bình luận xin bản mẫu là có gửi ngay, khớp 100% với những gì họ thấy trong video.
</RULE[real_live_asset_before_video]>
