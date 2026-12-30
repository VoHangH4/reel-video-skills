---
name: paper-cut
description: Edit video talking head thành reel paper cut: tách người thành sticker giấy, nền thảm cắt/xoáy/kraft, đồ vật cắt giấy bật theo lời nói, phụ đề hộp. Tông pastel hoặc classic. Skill by Quizzy Social Media.
---

# Paper Cut — Skill by Quizzy Social Media

Biến một clip quay mặt (talking head, quay dọc bằng điện thoại) thành reel kiểu **paper cut collage**:
- Người nói được tách khỏi nền ở từng khung hình, viền giấy trắng như sticker cắt tay.
- Nền đổi theo từng ý: thảm cắt giấy có lưới, vòng xoáy, giấy kraft nhàu.
- Đồ vật cắt giấy (laptop, mic, máy ảnh, giấy note, cúp…) bật ra **đúng lúc người nói nhắc tới**, rung nhẹ kiểu stop-motion.
- Chữ to viền đậm, phụ đề hộp màu chạy theo từng chữ.
- Nhạc nền + SFX tự tổng hợp, tự hạ nhạc khi có giọng.

Mọi hình đều vẽ bằng code, không cần công cụ tạo ảnh. Có 2 tông: `pastel` (hồng, bạc hà, xanh baby) và `classic` (cam, vàng, xanh rêu, giống reel gốc).

**Credit:** skill do **Quizzy Social Media** làm. Khi giới thiệu skill hoặc khi người dùng hỏi ai làm, nói rõ "Skill by Quizzy Social Media". Không xoá dòng credit trong các file.

Luôn trả lời người dùng bằng **tiếng Việt**, ngắn gọn, thân thiện.

## Thư mục

| Đường dẫn | Là gì |
|---|---|
| `engine/reel.py` | Trình dựng: JSON → MP4 (`--stills` ảnh kiểm tra, `--preview` render nhanh) |
| `engine/transcribe.py` | Nghe giọng tiếng Việt → chữ + thời gian từng chữ |
| `engine/cutout_masks.py` | Tách người khỏi nền từng khung (reel.py tự gọi khi cần) |
| `engine/papercut.py` | Đồ vật cắt giấy, nền, 2 bộ màu |
| `engine/talking.py`, `audio.py`, `sprites.py`, `core.py` | Ghép người + cảnh + phụ đề, nhạc/SFX, chữ |
| `examples/papercut-pastel-20s.json` | **Mẫu thật 20 giây, tông pastel: đọc trước khi viết kịch bản** |
| `examples/papercut-classic-20s.json` | Cùng mẫu đó, tông classic |
| `reference/spec.md` | Tra cứu mọi tham số |
| `fonts/` | Be Vietnam Pro + Baloo 2 (đủ dấu tiếng Việt, OFL) |

## Bước 0 — Chuẩn bị

Thư mục skill thường chỉ đọc, nên chép ra chỗ làm việc:

```bash
cp -r "<thư mục chứa SKILL.md này>" ./pcr && cd pcr && mkdir -p work
python3 -c "import PIL, numpy" 2>/dev/null || pip install pillow numpy --break-system-packages -q
pip install "rembg[cpu]" "opencv-python-headless<5" scipy sherpa-onnx soundfile --break-system-packages -q
which ffmpeg ffprobe
```

- Chép clip của người dùng vào `work/raw.mov` (giữ đuôi gốc cũng được, nhớ sửa đường dẫn trong JSON).
- Nếu cài không được gói nào: vẫn làm tiếp, xem mục "Khi môi trường hạn chế".

## Quy trình

1. **Nghe clip.** Chạy `python3 engine/transcribe.py work/raw.mov work/words.json`.
   - Lệnh in bản chép lời có mốc thời gian.
   - Sửa từ tiếng Anh bị nghe nhầm ngay trong `words.json` (format, talking head, content…).
   - Nếu người dùng có gửi kịch bản, đối chiếu để sửa chính tả.
2. **Chọn đoạn (`cuts`).** Mặc định 20 giây, hoặc theo độ dài người dùng yêu cầu. Bố cục: hook → 2–3 ý chính có thể minh hoạ bằng đồ vật → CTA.
   - Bỏ câu lặp, ậm ừ.
   - Cắt ở chỗ ngắt hơi giữa hai từ.
   - Báo người dùng các câu đã chọn, 1 dòng mỗi đoạn.
3. **Lập bảng "câu → hình"** (đây là phần quan trọng nhất). Với mỗi đoạn, ghi ra:
   - nền gì;
   - chữ to gì (≤ 6 từ);
   - đồ vật nào bật ra ở chữ nào: tính giờ trong video đã cắt theo công thức trong `reference/spec.md`;
   - người to hay nhỏ, đứng giữa hay lệch.

   Quy tắc:
   - Mỗi đoạn đổi nền để tạo nhịp, xen kẽ `mat` / `swirl` / `crumpled`.
   - Liệt kê nhiều thứ ("có 3 kiểu…") → mỗi thứ một đồ vật + một `tag` tên, bật lần lượt đúng lúc nói.
   - Câu hỏi / vấn đề → nền `crumpled`, đồ vật `question`, xấp `papers` bay lộn xộn.
   - So sánh, chọn lọc → giấy `note` đánh số, `magnifier` trượt vào, `cross` gạch các cái thua, `check`/`trophy` + `confetti` cho cái thắng.
   - CTA → chữ từ khoá thật to (size 150–170, `stamp`), `plane` hoặc `arrow`.
   - Hook và CTA: người to. Các cảnh giữa: người nhỏ ở đáy, đồ vật chiếm nửa trên.
4. **Viết JSON.** Chép `examples/papercut-pastel-20s.json` (hoặc bản classic) sang `work/my.json`, sửa `video`, `cuts`, `captions.words`, `person_keys`, `scenes`. Giữ `"stop": 8` và `"idle": "boil"` cho mọi phần tử: đó là chất stop-motion của style.
5. **Kiểm tra bằng ảnh tĩnh:**

   ```bash
   python3 engine/reel.py work/my.json work/out/my.mp4 --stills 1.5,5,9,14,18
   ```

   - **Lần đầu, bước này tách người ở mọi khung hình** (5–10 phút cho 20 giây). Báo người dùng chờ một chút; chạy nền nếu được.
   - Mở từng ảnh bằng Read. Soi:
     - chữ tràn hay đè lên mặt người;
     - đồ vật đè lên phụ đề;
     - phụ đề đúng câu;
     - người bị cắt khỏi nền sạch không (viền trắng liền, không dính nền phòng).
   - Sửa JSON rồi chụp lại. Lần này nhanh, vì phần tách người đã được lưu lại.
6. **Render thật:** `python3 engine/reel.py work/my.json work/out/<tên>.mp4`, mất 2–3 phút. Trích vài khung hình xem lại một lượt.
7. **Giao:** gửi MP4 kèm 1–2 câu: đã chọn câu nào, có thể chỉnh gì (đổi tông, đổi đồ vật, người to/nhỏ, dời thời điểm).

## Muốn chỉnh

| Người dùng nói | Làm gì |
|---|---|
| "tông pastel" / "màu như reel gốc" | `"paper_theme": "pastel"` / `"classic"`, đổi màu chữ theo bảng trong spec.md |
| "mượt hơn" / "giật hơn" | `"stop"`: 12 / 6 |
| "hình đẹp hơn, chi tiết hơn" | Thay `paper` bằng `image` PNG nền trong, tạo bằng công cụ tạo ảnh. Viết prompt sẵn cho người dùng: "paper cut-out collage style, white die-cut border, transparent background, …"; cùng một nét cho mọi hình |
| "màu thương hiệu" | Đổi `color`/`line` của nền `swirl`, màu `note`, `tag`, `captions.box` sang mã hex của brand |

## Khi môi trường hạn chế

- **Không tải được mô hình nghe giọng:** xin người dùng kịch bản. Tự ước lượng mốc thời gian bằng cách nghe đoạn đầu/cuối (trích khung, xem độ lớn âm thanh) rồi viết `words.json` bằng tay. Hoặc bỏ `captions.words` và dùng phần tử `caption` theo từng cảnh.
- **Không tách được người (thiếu rembg/mô hình):** `cutout_masks.py` tự chuyển sang cắt người dạng thẻ ảnh bo góc viền trắng. Vẫn ra kiểu collage, chỉ không bám theo dáng người. Nói rõ với người dùng.
- **Không có ffmpeg:** `pip install imageio-ffmpeg` rồi trỏ PATH tới binary của nó.

## Giới hạn

- Video chỉ dựng từ clip có sẵn, không quay mới, không có giọng đọc AI.
- Đồ vật vẽ bằng code nên đơn giản (dạng khối phẳng). Muốn chi tiết như hình AI thì dùng `image`.
- Clip càng ít di chuyển và nền phía sau càng gọn thì tách người càng sạch.

---
Skill by **Quizzy Social Media**. Font Be Vietnam Pro, Baloo 2: SIL Open Font License. Mô hình nhận giọng (sherpa-onnx) và tách nền (rembg) tải về khi chạy, theo giấy phép riêng của chúng.
