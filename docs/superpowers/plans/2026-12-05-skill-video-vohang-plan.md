# Skill Video Võ Hằng (`04-vohang-reel-studio`) Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Xây dựng trọn gói Skill sản xuất video Reel `9:16` cá nhân hóa `04-vohang-reel-studio` nối trực tiếp kho Google Drive độc lập `skill-video-vohang/` (`723` tài nguyên + bộ Filter làm đẹp), tích hợp cổng duyệt Storyboard chụp nguyên khung ghép `1080x1920` linh hoạt cỡ mặt (`speaker_layout`), thao tác trình duyệt Web thực tế tại thời điểm hiện tại, và lưu vết đầy đủ trên GitHub.

**Architecture:** Tách toàn bộ phần xử lý nặng và lặp lại sang 6 kịch bản Python tất định (chạy tốn `0` token suy luận) giao tiếp qua một tệp dữ liệu duy nhất `storyboard.json`. Kho tài nguyên lưu trữ đám mây độc lập tại `skill-video-vohang/` trên Google Drive của Võ Hằng, kết nối với máy cục bộ qua chỉ mục nhẹ `drive_catalog.json` và bộ nhớ đệm `output/_drive_cache/`.

**Tech Stack:** Python 3.11+ (`stdlib`, `faster-whisper`, `pillow`, `opencv-python`, `mediapipe<0.10.22`), FFmpeg/FFprobe, HyperFrames CLI (`npx hyperframes` + GSAP), Google Drive CLI (`gdrive`), `unittest` / `pytest`.

**Spec:** `docs/superpowers/specs/2026-12-05-skill-video-vohang-design.md`

## Global Constraints

- Không sử dụng ký tự em-dash (`U+2014`) trong bất kỳ mã nguồn, phụ đề, kịch bản hay tài liệu nào; với font `Mali`, luôn dùng dấu chấm giữa `·` (`U+00B7`) thay cho `•` (`U+2022`).
- Hệ màu bắt buộc: Hướng B Đại Lâm Mộc (`Linen #F5F0E6`, `Card #FCFBF7`, `Oat #EDE6D6`, `Ink #13221C`, `Forest #1B4332`, `Muted #4A5D52`, `Sprout #16A34A`, `Sun #FDE047` chữ `#13221C` viền `#CA8A04`, `Stream #0284C7`, `Error #991B1B`/`#FEE2E2`).
- Tuyệt đối không đụng chạm thư mục `TeleGravity/` trên Google Drive; kho mới bắt buộc nằm độc lập tại cấp gốc `skill-video-vohang/`.
- Không tự ý xóa bất kỳ tệp tin hiện có nào khi chưa hỏi ý kiến Võ Hằng; mọi tạo mới/chỉnh sửa file trong workspace bắt buộc ghi nhật ký vào `CHANGES.log`.
- Không đưa file `.mp4`, `.m4a`, `.wav`, `output/`, `_drive_cache/` vào Git; mọi chặng hoàn thành đều commit và push lên `https://github.com/VoHangH4/reel-video-skills.git`.

---

## Bản Đồ Tệp Tin Sẽ Tạo / Cập Nhật

- `04-vohang-reel-studio/resources/brand_kit.json`: Cấu hình máy đọc cho 10 mã màu Hướng B, font chữ, vùng an toàn `9:16`.
- `04-vohang-reel-studio/resources/filters/01_Moc_Sang_Am_Nhanh.json`: Preset lọc sáng ấm nhanh bằng FFmpeg + 3D LUT (`~3s`).
- `04-vohang-reel-studio/resources/filters/02_Trang_Diem_Moi_Hong_Gom_Toc.json`: Preset AI gom tóc con + trang điểm 5 lớp tự nhiên.
- `04-vohang-reel-studio/resources/filters/03_Ro_Net_Cong_So.json`: Preset trang điểm sắc nét vừa phải cho video hướng dẫn chuyên môn.
- `04-vohang-reel-studio/resources/filters/Warm_Morning_Linen.cube`: File 3D LUT chuẩn `.cube` (tương thích FFmpeg `lut3d` & CapCut).
- `04-vohang-reel-studio/scripts/query_catalog.py`: Công cụ CLI tra cứu nhanh kho `drive_catalog.json` trả về top `N` kết quả nhẹ token.
- `04-vohang-reel-studio/scripts/clone_and_sync_drive.py`: Khởi tạo `skill-video-vohang/` trên Google Drive, chép đám mây `723` file có lưu trạng thái resume, tải 4 file Filter mẫu lên Drive và sinh `drive_config.json` + `drive_catalog.json`.
- `04-vohang-reel-studio/scripts/fetch_drive_assets.py`: Tải theo yêu cầu (`On-Demand`) các `drive_id` từ `storyboard.json` về `output/_drive_cache/`.
- `04-vohang-reel-studio/scripts/auto_draft_storyboard.py`: Trích PCM `16kHz` bằng `wave`, chạy `faster-whisper`, gom câu, phát hiện câu lặp/nghỉ dài và sinh `storyboard.json` nháp.
- `04-vohang-reel-studio/scripts/process_speaker_video.py`: Cắt ghép CFR `30fps`, khử ồn giọng `-16 LUFS`, áp Filter `.cube` hoặc MediaPipe `static_image_mode=True` tuần tự.
- `04-vohang-reel-studio/scripts/compile_reel_huong_b.py`: Trình biên dịch `storyboard.json` -> dự án HyperFrames (`index.html`, `hyperframes.json`, `phu-de.srt`) hỗ trợ 4 chế độ `speaker_layout` (`hero`, `pip_left`, `bottom_card`, `hidden`) và 7 `visual_type`.
- `04-vohang-reel-studio/scripts/render_storyboard_preview.py`: Chạy `npx hyperframes snapshot` tại điểm giữa từng cảnh và xuất tài liệu Bảng Storyboard Khung Hình Ghép `9:16` hoàn chỉnh.
- `04-vohang-reel-studio/tests/test_studio_pipeline.py`: Bộ kiểm thử tự động kiểm tra Brand Kit, LUT `.cube`, tra cứu Catalog, quy đổi thời gian cắt vấp và trình biên dịch HyperFrames (`0` em-dash, đủ `speaker_layout`).
- `04-vohang-reel-studio/SKILL.md` & `04-vohang-reel-studio/README.md`: Quy trình điều phối 4 bước (ưu tiên Live Browser Capture trên nền tảng đã đăng nhập) và tài liệu hướng dẫn.
- `README.md`: Cập nhật danh mục kỹ năng thứ 04 và liên kết `BRAND_KIT_VO_HANG.md`.

---

### Task 1: Khởi Tạo Brand Kit, Bộ Filter `.cube`/`.json` & Công Cụ Tra Cứu Mục Lục Nhẹ Token

**Files:**
- Create: `04-vohang-reel-studio/resources/brand_kit.json`
- Create: `04-vohang-reel-studio/resources/filters/Warm_Morning_Linen.cube`
- Create: `04-vohang-reel-studio/resources/filters/01_Moc_Sang_Am_Nhanh.json`
- Create: `04-vohang-reel-studio/resources/filters/02_Trang_Diem_Moi_Hong_Gom_Toc.json`
- Create: `04-vohang-reel-studio/resources/filters/03_Ro_Net_Cong_So.json`
- Create: `04-vohang-reel-studio/scripts/query_catalog.py`
- Test: `04-vohang-reel-studio/tests/test_studio_pipeline.py`

**Interfaces:**
- Consumes: `BRAND_KIT_VO_HANG.md`
- Produces:
  - `query_catalog.search_entries(catalog: list[dict], category: str = "", query: str = "", limit: int = 5) -> list[dict]`
  - Valid `17x17x17` 3D LUT file `Warm_Morning_Linen.cube` usable by `ffmpeg -vf lut3d=...`

- [ ] **Step 1: Viết kiểm thử tự động cho Brand Kit, LUT `.cube` và `query_catalog.py`**

Tạo file `04-vohang-reel-studio/tests/test_studio_pipeline.py`:

```python
import json
import sys
import unittest
from pathlib import Path

STUDIO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(STUDIO_ROOT / "scripts"))


class TestTask1BrandAndCatalog(unittest.TestCase):
    def test_brand_kit_colors_and_no_emdash(self):
        bk_path = STUDIO_ROOT / "resources" / "brand_kit.json"
        self.assertTrue(bk_path.exists(), "brand_kit.json must exist")
        raw = bk_path.read_text(encoding="utf-8")
        self.assertNotIn("\u2014", raw)
        bk = json.loads(raw)
        self.assertEqual(bk["colors"]["linen"], "#F5F0E6")
        self.assertEqual(bk["colors"]["card"], "#FCFBF7")
        self.assertEqual(bk["colors"]["forest"], "#1B4332")
        self.assertEqual(bk["colors"]["sun"], "#FDE047")

    def test_lut_cube_valid_header_and_grid(self):
        lut_path = STUDIO_ROOT / "resources" / "filters" / "Warm_Morning_Linen.cube"
        self.assertTrue(lut_path.exists(), "Warm_Morning_Linen.cube must exist")
        lines = [
            ln.strip()
            for ln in lut_path.read_text(encoding="utf-8").splitlines()
            if ln.strip() and not ln.startswith("#")
        ]
        self.assertIn("LUT_3D_SIZE 17", lines)
        rgb_lines = [ln for ln in lines if ln[0].isdigit()]
        self.assertEqual(len(rgb_lines), 17 * 17 * 17)

    def test_query_catalog_filters_and_limits(self):
        import query_catalog

        sample = [
            {"id": "id1", "category": "Nhạc nền", "group": "20 Chuyên gia - piano tối giản", "name": "Piano mộc nhẹ.mp3", "duration_sec": 120.0},
            {"id": "id2", "category": "Âm thanh", "group": "03 Pop, click cho nhãn chữ", "name": "Pop nhẹ explainer.mp3", "duration_sec": 0.3},
            {"id": "id3", "category": "Source B roll", "group": "22 Luật, kế toán, tư vấn", "name": "Bàn làm việc sổ sách.mp4", "duration_sec": 8.5},
        ]
        res = query_catalog.search_entries(sample, category="nhạc", query="piano", limit=2)
        self.assertEqual(len(res), 1)
        self.assertEqual(res[0]["id"], "id1")


if __name__ == "__main__":
    unittest.main()
```

- [ ] **Step 2: Chạy kiểm thử xác nhận trạng thái FAIL ban đầu**

Run: `python -m unittest discover -s "04-vohang-reel-studio/tests" -p "test_*.py" -v`
Expected: FAIL (`AssertionError: False is not true : brand_kit.json must exist`)

- [ ] **Step 3: Tạo `brand_kit.json`, 3 preset `.json`, file `Warm_Morning_Linen.cube` và `query_catalog.py`**

Tạo `04-vohang-reel-studio/resources/brand_kit.json` khớp 10 mã màu từ `BRAND_KIT_VO_HANG.md`, sinh bảng `17x17x17` ấm nhẹ cho `Warm_Morning_Linen.cube` (nâng sáng nhẹ midtones và khử ám xanh lạnh camera trước), 3 file cấu hình Filter JSON, và viết `04-vohang-reel-studio/scripts/query_catalog.py` hỗ trợ tìm kiếm không phân biệt hoa thường/dấu với giới hạn mặc định `--limit 5`.

- [ ] **Step 4: Chạy lại kiểm thử xác nhận PASS và ghi `CHANGES.log` + Commit**

Run: `python -m unittest discover -s "04-vohang-reel-studio/tests" -p "test_*.py" -v`
Expected: PASS (`Ran 3 tests ... OK`)

---

### Task 2: Sao Chép Đám Mây Kho `skill-video-vohang/` Trên Google Drive & Cơ Chế Tải Đệm

**Files:**
- Create: `04-vohang-reel-studio/scripts/clone_and_sync_drive.py`
- Create: `04-vohang-reel-studio/scripts/fetch_drive_assets.py`
- Create: `04-vohang-reel-studio/resources/drive_config.json`
- Create: `04-vohang-reel-studio/resources/drive_catalog.json`
- Modify: `04-vohang-reel-studio/tests/test_studio_pipeline.py`

**Interfaces:**
- Consumes: Nguồn tham chiếu `Brand A` (`1eebjq7XgI5QkqFT-rDDG6a6tlV7BIdiV`) qua `gdrive` CLI.
- Produces:
  - Cây thư mục độc lập `skill-video-vohang/` trên Google Drive của Võ Hằng (`01_Video_Tho`, `02_Video_Thanh_Pham`, `03_Kho_Nguyen_Lieu` cùng toàn bộ tài nguyên đã chép sang quyền sở hữu `voh288256@gmail.com`).
  - `fetch_drive_assets.ensure_cached(file_id: str, cache_dir: Path, catalog_map: dict[str, dict]) -> Path`

- [ ] **Step 1: Bổ sung kiểm thử đơn vị cho logic ánh xạ thư mục, resume state và bộ nhớ đệm `_drive_cache`**

Thêm class `TestTask2DriveSyncAndCache` vào `04-vohang-reel-studio/tests/test_studio_pipeline.py` kiểm tra hàm chuẩn hóa tên cache `safe_cache_filename(file_id, name)` và cơ chế bỏ qua tải mạng khi file đã tồn tại trong `_drive_cache/`.

- [ ] **Step 2: Viết `clone_and_sync_drive.py` và `fetch_drive_assets.py`**

- `clone_and_sync_drive.py` hỗ trợ 2 lệnh:
  - `--bootstrap-from-brand-a`: Kiểm tra hoặc tạo thư mục gốc `skill-video-vohang` trên Drive gốc (tuyệt đối không chạm `TeleGravity`), tạo `01_Video_Tho`, `02_Video_Thanh_Pham`, `03_Kho_Nguyen_Lieu` (`00_Filter_Lam_Dep`, `00_Broll_Ca_Nhan`, `01_Am_Thanh_SFX`, `02_Nhac_Nen`, `03_Hieu_Ung_Va_Lottie`, `04_Chuyen_Canh`, `05_Broll_Da_Nganh`), tải 4 file Filter chuẩn từ `resources/filters/` lên `00_Filter_Lam_Dep`, và chạy sao chép đám mây đa luồng an toàn (`ThreadPoolExecutor(max_workers=6)`) qua `gdrive mutate cp` kèm lưu file tiến trình `output/_drive_clone_state.json` để chống trùng lặp nếu chạy lại.
  - `--rescan`: Quét lại `03_Kho_Nguyen_Lieu` trên Drive của Võ Hằng để cập nhật `resources/drive_catalog.json` bất kỳ khi nào Võ Hằng thêm/sửa/xóa file cá nhân.
- `fetch_drive_assets.py`: Đọc `storyboard.json`, gom danh sách `drive_id` (BGM, SFX, Lottie, B-roll, Filter), kiểm tra `output/_drive_cache/` và chỉ gọi `gdrive readonly download` cho những file chưa có trong cache.

- [ ] **Step 3: Thực thi sao chép đám mây tạo kho `skill-video-vohang/` thực tế trên Drive và xuất `drive_catalog.json`**

Run:
```powershell
python "04-vohang-reel-studio/scripts/clone_and_sync_drive.py" --bootstrap-from-brand-a
python -m unittest discover -s "04-vohang-reel-studio/tests" -p "test_*.py" -v
```
Expected: Cây thư mục `skill-video-vohang` được tạo sạch sẽ trên Google Drive `voh288256@gmail.com`, toàn bộ tài nguyên và 4 file Filter có mặt trên Drive của Võ Hằng, `drive_catalog.json` lưu đầy đủ ID mới.

- [ ] **Step 4: Ghi `CHANGES.log` và Commit chặng 2**

---

### Task 3: Bộ Phân Tích Giọng Thật, Lọc Câu Vấp & Hậu Kỳ Người Nói Theo Filter

**Files:**
- Create: `04-vohang-reel-studio/scripts/auto_draft_storyboard.py`
- Create: `04-vohang-reel-studio/scripts/process_speaker_video.py`
- Modify: `04-vohang-reel-studio/tests/test_studio_pipeline.py`

**Interfaces:**
- Produces:
  - `auto_draft_storyboard.segment_and_detect_retakes(words: list[dict], pause_sec: float = 0.48) -> tuple[list[dict], list[dict]]` (trả về `(kept_segments, cut_segments)`)
  - `auto_draft_storyboard.remap_words_to_stitched(words: list[dict], keep_segments: list[dict]) -> list[dict]`
  - `process_speaker_video.process_aroll(raw_video: Path, keep_segments: list[dict], filter_config: dict, out_video: Path, out_voice: Path) -> dict`

- [ ] **Step 1: Viết kiểm thử tự động cho thuật toán phát hiện câu nói lặp và quy đổi mốc chữ (`remap_words_to_stitched`)**

Thêm `TestTask3TranscriptAndRemap` vào `test_studio_pipeline.py`: kiểm tra chuỗi câu lặp kiểu *"Lý do là vì mình mới... Lý do là vì mình mới tả đồ vật"* tự động đánh dấu câu đầu vào `cut_segments` và giữ câu hoàn chỉnh sau vào `kept_segments`; kiểm tra `remap_words_to_stitched` tính đúng mốc giây mới sau khi cắt bỏ đoạn giữa.

- [ ] **Step 2: Triển khai `auto_draft_storyboard.py` và `process_speaker_video.py`**

- `auto_draft_storyboard.py`: Giải mã âm thanh `16kHz` mono bằng `ffmpeg` -> đọc mảng `float32` qua module `wave` chuẩn -> chạy `faster-whisper` (`word_timestamps=True`) -> tách câu theo khoảng lặng, loại câu lặp tiền tố (`similarity / prefix match`), chia cụm phụ đề 5–9 chữ không lẻ 1–2 chữ cuối dòng, và khởi tạo `storyboard.json` nháp.
- `process_speaker_video.py`: Cắt nối các khoảng `keep_segments` về chuẩn `30fps` CFR + khử ồn giọng nói `-16 LUFS`. Nếu `filter_config["engine"] == "ffmpeg_lut"`, áp trực tiếp file `.cube` + làm mịn nhẹ trong vài giây; nếu `filter_config["engine"] == "mediapipe_makeup"`, chạy tuần tự `static_image_mode=True` trên Python 3.11 (`mediapipe<0.10.22`) để gom tóc con ngoài rìa và phủ 5 lớp trang điểm tự nhiên không làm hồng răng.

- [ ] **Step 3: Chạy bộ kiểm thử xác nhận PASS, ghi `CHANGES.log` và Commit chặng 3**

Run: `python -m unittest discover -s "04-vohang-reel-studio/tests" -p "test_*.py" -v`
Expected: PASS

---

### Task 4: Trình Biên Dịch HyperFrames Hướng B Đa Chế Độ `speaker_layout` & Chụp Bảng Storyboard Ghép `9:16`

**Files:**
- Create: `04-vohang-reel-studio/scripts/compile_reel_huong_b.py`
- Create: `04-vohang-reel-studio/scripts/render_storyboard_preview.py`
- Modify: `04-vohang-reel-studio/tests/test_studio_pipeline.py`

**Interfaces:**
- Consumes: `storyboard.json`, `brand_kit.json`, processed `aroll.mp4` + `voice_clean.wav`
- Produces:
  - Dự án HyperFrames hoàn chỉnh (`index.html`, `hyperframes.json`, `phu-de.srt`) đạt `0` lỗi lint trên `npx hyperframes lint`
  - Bảng Storyboard Markdown nhúng ảnh chụp nguyên khung `1080x1920` của từng phân cảnh (`storyboard_review.md`)

- [ ] **Step 1: Viết kiểm thử cho `compile_reel_huong_b.py` (kiểm tra 4 trạng thái `speaker_layout`, xuất `.srt`, cấm `U+2014`)**

Thêm `TestTask4CompilerHuongB` vào `test_studio_pipeline.py`: truyền một `storyboard.json` có cảnh 1 `speaker_layout: "hero"`, cảnh 2 `speaker_layout: "pip_left"`, cảnh 3 `speaker_layout: "bottom_card"`, cảnh 4 `speaker_layout: "hidden"` -> xác minh HTML sinh ra có đủ tween GSAP chuyển đổi mượt kích thước/vị trí `#vid-stage`, có dải chân trang thương hiệu, không chứa `U+2014`, và file `phu-de.srt` đúng chuẩn thời gian `HH:MM:SS,mmm`.

- [ ] **Step 2: Triển khai `compile_reel_huong_b.py` và `render_storyboard_preview.py`**

- `compile_reel_huong_b.py`: Hỗ trợ đầy đủ cả 2 dòng video (`storytelling_reel` và `tool_walkthrough_pip` chuẩn Phương án B `1080x1920`), tự động biến đổi mượt `#vid-stage` giữa `hero` (`860x1160` trung tâm), `pip_left` (`248x326` góc dưới trái), `bottom_card` (`560x680` nửa dưới) và `hidden` (`opacity: 0`), đồng thời hỗ trợ chèn ảnh chụp màn hình thật từ Live Browser Capture (`screen_spotlight` với zoom, `hl-box`, `callout-card`, con trỏ click + sóng, `formula_overlay`), clip B-roll, sticker Lottie `.json` và chia làn SFX tự động trên track `6, 7, 8`.
- `render_storyboard_preview.py`: Tự động chạy `npx --yes hyperframes snapshot` tại điểm giữa của mọi phân cảnh trong `storyboard.json` (chỉ mất ~6 giây) và sinh file `storyboard_review.md` hiển thị nguyên khung ghép `1080x1920` của từng cảnh + danh sách các đoạn nháp đã cắt bỏ để mở duyệt ngay cạnh khung chat.

- [ ] **Step 3: Chạy kiểm thử tự động + kiểm tra thực tế với `npx hyperframes check --json`**

Run: `python -m unittest discover -s "04-vohang-reel-studio/tests" -p "test_*.py" -v`
Expected: PASS (`0` lỗi)

- [ ] **Step 4: Ghi `CHANGES.log` và Commit chặng 4**

---

### Task 5: Đóng Gói `SKILL.md` (Ưu Tiên Live Browser Capture), Nối Lệnh `Video:`, Đồng Bộ `16:9` & Đẩy Lên GitHub

**Files:**
- Create: `04-vohang-reel-studio/SKILL.md`
- Create: `04-vohang-reel-studio/README.md`
- Modify: `README.md`
- Modify (Global Skill): `C:\Users\Admin\.gemini\config\skills\vohang-video-drive\SKILL.md`
- Create (Global Skill): `C:\Users\Admin\.gemini\config\skills\vohang-reel-studio\SKILL.md`
- Modify (Global Config): `C:\Users\Admin\.gemini\config\skills\minhdo-tutorial-video-factory\config.yaml`

- [ ] **Step 1: Viết `04-vohang-reel-studio/SKILL.md` và `README.md` chuẩn hóa quy trình 4 bước tiết kiệm token**

Quy định rõ trong `SKILL.md`:
1. Khi video là hướng dẫn công cụ (`tool_walkthrough_pip`), Agent ưu tiên mặc định gọi Subagent `browser` (`Model: "flash"`) truy cập trực tiếp vào nền tảng đã đăng nhập sẵn trên máy của Võ Hằng để thao tác trên giao diện mới nhất tại thời điểm hiện tại, ghi lại tọa độ click thực tế và che mờ thông tin nhạy cảm (`blur_regions`), tuyệt đối không tự vẽ giao diện giả khi trình duyệt truy cập được. (Nếu gặp màn hình yêu cầu đăng nhập lần đầu, tạm dừng báo Võ Hằng đăng nhập trên Browser Pane rồi tiếp tục).
2. Luôn chạy `render_storyboard_preview.py` tạo Bảng Storyboard Khung Hình Ghép `9:16` mở cạnh khung chat và dừng chờ Võ Hằng duyệt trước khi chạy lệnh `hyperframes render` nặng.

- [ ] **Step 2: Nâng cấp skill toàn cục `vohang-video-drive` (`Video:`), đăng ký `vohang-reel-studio` toàn cục và cập nhật `README.md` gốc**

Cập nhật `vohang-video-drive/SKILL.md` để khi Võ Hằng gõ `Video:` ở bất kỳ đâu, hệ thống trỏ về `D:\Antigravity\reel-video-skills\04-vohang-reel-studio\SKILL.md` và kho Google Drive `skill-video-vohang/` (giữ hoàn toàn nguyên vẹn thư mục `TeleGravity` cũ không đụng tới). Cập nhật `README.md` gốc của kho Git bổ sung `04-vohang-reel-studio` và `BRAND_KIT_VO_HANG.md`.

- [ ] **Step 3: Chạy kiểm định toàn diện cuối cùng (`verification-before-completion`), cập nhật `CHANGES.log` và Push lên GitHub**

Run:
```powershell
python -m unittest discover -s "04-vohang-reel-studio/tests" -p "test_*.py" -v
python "04-vohang-reel-studio/scripts/query_catalog.py" --query "piano" --limit 3
git status --short
git add .
git commit -m "feat: add 04-vohang-reel-studio skill with Drive catalog sync and composite storyboard gate"
git push origin master
```
Expected: Tất cả bài test PASS, `query_catalog.py` trả về đúng các bản nhạc Piano từ kho Drive `skill-video-vohang/` của Võ Hằng, `git status` sạch không dính file `.mp4`/`.wav`, lịch sử đẩy thành công lên `https://github.com/VoHangH4/reel-video-skills.git`.
