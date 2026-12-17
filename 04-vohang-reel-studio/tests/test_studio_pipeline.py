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


class TestTask2DriveSyncAndCache(unittest.TestCase):
    def test_parse_drive_id_and_cache_reuse(self):
        import tempfile
        import fetch_drive_assets

        fid = fetch_drive_assets.parse_drive_id_from_stdout(
            "Copied to: Pop nhẹ · Mixkit 3005.mp3 (ID: 1AbC_99-xyz)"
        )
        self.assertEqual(fid, "1AbC_99-xyz")

        calls = []

        def fake_dl(file_id: str, dst: Path):
            calls.append(file_id)
            dst.write_bytes(b"audio-bytes")

        with tempfile.TemporaryDirectory() as tmp:
            cdir = Path(tmp)
            cat_map = {"1AbC_99-xyz": {"name": "Pop nhẹ · Mixkit 3005.mp3"}}
            p1 = fetch_drive_assets.ensure_cached("1AbC_99-xyz", cdir, cat_map, downloader=fake_dl)
            p2 = fetch_drive_assets.ensure_cached("1AbC_99-xyz", cdir, cat_map, downloader=fake_dl)
            self.assertEqual(p1, p2)
            self.assertEqual(len(calls), 1, "Second call must hit local cache without network download")


class TestTask3TranscriptAndRemap(unittest.TestCase):
    def test_retake_detection_and_timestamp_remap(self):
        import auto_draft_storyboard as ads

        words = [
            # Retake 1 (aborted start: 0.0 -> 1.4s)
            {"w": "Lý", "s": 0.0, "e": 0.3},
            {"w": "do", "s": 0.3, "e": 0.6},
            {"w": "là", "s": 0.6, "e": 0.9},
            {"w": "mình", "s": 0.9, "e": 1.4},
            # Pause 1.6s -> Clean full take (3.0 -> 5.4s)
            {"w": "Lý", "s": 3.0, "e": 3.3},
            {"w": "do", "s": 3.3, "e": 3.6},
            {"w": "là", "s": 3.6, "e": 3.9},
            {"w": "mình", "s": 3.9, "e": 4.3},
            {"w": "mới", "s": 4.3, "e": 4.7},
            {"w": "tả", "s": 4.7, "e": 5.0},
            {"w": "đồ", "s": 5.0, "e": 5.2},
            {"w": "vật", "s": 5.2, "e": 5.4},
        ]
        kept, cuts = ads.segment_and_detect_retakes(words, pause_sec=0.5)
        self.assertEqual(len(cuts), 1)
        self.assertEqual(len(kept), 1)
        self.assertAlmostEqual(kept[0]["raw_start"], 3.0, places=2)

        remapped = ads.remap_words_to_stitched(words, kept)
        self.assertEqual(len(remapped), 8)
        self.assertAlmostEqual(remapped[0]["s"], 0.0, places=2)
        self.assertAlmostEqual(remapped[-1]["e"], 2.4, places=2)

        cues = ads.chunk_subtitles(remapped, max_words=8)
        self.assertGreaterEqual(len(cues), 1)
        for c in cues:
            total_w = len((c["pre"] + " " + c["kw"] + " " + c["post"]).split())
            self.assertGreaterEqual(total_w, 3)


class TestTask4CompilerHuongB(unittest.TestCase):
    def test_compile_all_speaker_layouts_and_srt(self):
        import tempfile
        import compile_reel_huong_b as comp

        with tempfile.TemporaryDirectory() as tmp:
            proj = Path(tmp) / "demo_proj"
            (proj / "media").mkdir(parents=True, exist_ok=True)
            (proj / "media" / "aroll_processed.mp4").write_bytes(b"fake-mp4")
            (proj / "media" / "voice_clean.wav").write_bytes(b"fake-wav")

            sb = {
                "meta": {
                    "slug": "demo_proj",
                    "mode": "tool_walkthrough_pip",
                    "ratio": "9:16",
                    "title": "Demo 4 Cỡ Mặt Linh Hoạt",
                    "total_duration": 16.0,
                    "filter_preset": "01_Moc_Sang_Am_Nhanh",
                },
                "keep_segments": [{"seg_id": "u01", "raw_start": 0.0, "raw_end": 16.0, "transcript": "Demo"}],
                "cut_segments": [{"seg_id": "u00", "raw_start": 0.0, "raw_end": 2.0, "reason": "Nháp", "transcript": "À"}],
                "scenes": [
                    {
                        "id": "sc1", "start": 0.0, "end": 4.0, "speaker_layout": "hero",
                        "step_index": 0, "step_badge": "MỞ ĐẦU",
                        "header_sans": "Mở đầu mặt lớn", "header_hand": "kết nối tự nhiên",
                        "visual_type": "hero_talking", "visual_payload": {},
                    },
                    {
                        "id": "sc2", "start": 4.0, "end": 8.0, "speaker_layout": "pip_left",
                        "step_index": 1, "step_badge": "BƯỚC 1",
                        "header_sans": "Bước 1 thao tác thật", "header_hand": "thu nhỏ góc trái",
                        "visual_type": "screen_spotlight",
                        "visual_payload": {
                            "url": "https://notion.so",
                            "image": "",
                            "zoom": {"scale": 1.25, "origin": "40% 50%", "at_sec": 0.8},
                            "cursor": {"from_x": 500, "from_y": 300, "to_x": 320, "to_y": 420, "at_sec": 0.6, "click": True},
                        },
                    },
                    {
                        "id": "sc3", "start": 8.0, "end": 12.0, "speaker_layout": "bottom_card",
                        "step_index": 2, "step_badge": "GHI NHỚ",
                        "header_sans": "Thẻ nổi phía trên", "header_hand": "mặt ở nửa dưới",
                        "visual_type": "floating_cards",
                        "visual_payload": {"cards": [{"title": "Ý 1", "desc": "Chia nhỏ đầu việc"}]},
                    },
                    {
                        "id": "sc4", "start": 12.0, "end": 16.0, "speaker_layout": "hidden",
                        "step_index": 3, "step_badge": "TỔNG KẾT",
                        "header_sans": "Tổng kết 3 bước", "header_hand": "lưu lại áp dụng ngay",
                        "visual_type": "outro_recap",
                        "visual_payload": {"steps": [{"title": "Bước 1", "desc": "Mở trang"}, {"title": "Bước 2", "desc": "Gõ 3 ý"}, {"title": "Bước 3", "desc": "Gửi"}]},
                    },
                ],
                "subtitles": [
                    {"id": "c01", "start": 0.2, "end": 3.8, "pre": "Xin chào ", "kw": "mọi người", "post": " nhé"},
                    {"id": "c02", "start": 4.2, "end": 7.8, "pre": "Bấm vào ", "kw": "nút Tạo mới", "post": ""},
                ],
            }
            sb_path = proj / "storyboard.json"
            sb_path.write_text(json.dumps(sb, ensure_ascii=False, indent=2), encoding="utf-8")

            res = comp.compile_project(sb_path)
            html_txt = Path(res["index_html"]).read_text(encoding="utf-8")
            srt_txt = Path(res["srt_file"]).read_text(encoding="utf-8")

            self.assertNotIn("\u2014", html_txt)
            self.assertIn("#F5F0E6", html_txt)
            self.assertIn("#FDE047", html_txt)
            self.assertIn("scale: 2.9", html_txt)  # hero layout transform
            self.assertIn("00:00:00,200 --> 00:00:03,800", srt_txt)


class TestTask5LandscapeAndUserVoice(unittest.TestCase):
    def test_prep_user_voice_filter_and_sentence_grouping(self):
        import prep_user_voice as puv

        af_default = puv.build_audio_filter_chain(trim_silence=False)
        self.assertIn("loudnorm=I=-16", af_default)
        self.assertIn("afftdn", af_default)
        af_trim = puv.build_audio_filter_chain(trim_silence=True)
        self.assertIn("stop_periods=-1", af_trim)

        words = [
            {"word": "Bước", "start": 0.0, "end": 0.3},
            {"word": "một.", "start": 0.3, "end": 0.6},
            {"word": "Mở", "start": 1.4, "end": 1.7},
            {"word": "ChatGPT.", "start": 1.7, "end": 2.3},
        ]
        sents = puv.group_words_into_sentences(words, pause_threshold=0.45)
        self.assertEqual(len(sents), 2)
        self.assertEqual(sents[0]["text"], "Bước một.")
        self.assertAlmostEqual(sents[1]["start"], 1.4, places=2)

    def test_compile_landscape_16x9_registers_timeline_and_ids(self):
        import tempfile
        import compile_landscape_huong_b as cl

        with tempfile.TemporaryDirectory() as tmp:
            proj = Path(tmp) / "demo_16x9"
            (proj / "assets" / "audio").mkdir(parents=True, exist_ok=True)
            (proj / "assets" / "screens").mkdir(parents=True, exist_ok=True)
            (proj / "assets" / "audio" / "voice_vohang_clean.wav").write_bytes(b"RIFF0000WAVE")
            (proj / "assets" / "screens" / "s1.png").write_bytes(b"\x89PNG\r\n\x1a\n")

            sb = {
                "meta": {
                    "title": "Demo 16:9",
                    "brand_name": "Võ Hằng · Mẹ Xanh Lá",
                    "duration_sec": 12.0,
                    "voiceover_file": "assets/audio/voice_vohang_clean.wav",
                    "voiceover_start_sec": 0.15,
                    "voiceover_duration_sec": 11.0,
                },
                "scenes": [
                    {
                        "id": "sc1",
                        "start": 0.0,
                        "duration": 6.0,
                        "step_badge": "BƯỚC 1",
                        "step_title": "Dán yêu cầu vào ChatGPT",
                        "screen_file": "assets/screens/s1.png",
                        "subtitles": [{"start": 0.2, "duration": 4.0, "text": "ChatGPT trả ra đoạn code.", "kw": "đoạn code"}],
                    },
                    {
                        "id": "sc2",
                        "start": 6.0,
                        "duration": 6.0,
                        "visual_type": "brand_signature_outro",
                        "signature_name": "VÕ HẰNG · MẸ XANH LÁ",
                    },
                ],
            }
            sb_path = proj / "storyboard.json"
            sb_path.write_text(json.dumps(sb, ensure_ascii=False, indent=2), encoding="utf-8")
            hf_dir = cl.compile_project(sb_path)
            html_txt = (hf_dir / "index.html").read_text(encoding="utf-8")

            self.assertIn('window.__timelines["main"] = tl;', html_txt)
            self.assertIn('id="aud-voice"', html_txt)
            self.assertIn('id="aud-bgm"', html_txt)
            self.assertNotIn("Gỡ việc cho người nhiều vai", html_txt)
            self.assertNotIn("\u2014", html_txt)

    def test_compile_reel_minimal_a_dual_safe_zone_and_zero_bgm(self):
        import tempfile
        import compile_reel_minimal_a as cm

        with tempfile.TemporaryDirectory() as tmp:
            proj = Path(tmp) / "demo_minimal"
            (proj / "assets" / "screens").mkdir(parents=True, exist_ok=True)
            (proj / "assets" / "screens" / "s1.png").write_bytes(b"\x89PNG\r\n\x1a\n")

            sb = {
                "meta": {
                    "title": "Demo Minimal A",
                    "brand_name": "Võ Hằng · Mẹ Xanh Lá",
                    "duration_sec": 10.0,
                    "voiceover_file": "",
                },
                "scenes": [
                    {
                        "id": "sc1",
                        "start": 0.0,
                        "duration": 6.0,
                        "step_label": "Bước 1 · Test tối giản",
                        "screen_file": "assets/screens/s1.png",
                        "zoom": {"scale": 1.45, "cx": 500, "cy": 300, "at_offset_sec": 1.0},
                        "subtitles": [{"start": 0.2, "duration": 3.5, "text": "Bấm nút Sao chép mã."}],
                    },
                    {
                        "id": "sc2",
                        "start": 6.0,
                        "duration": 4.0,
                        "visual_type": "brand_signature_outro",
                        "signature_name": "VÕ HẰNG · MẸ XANH LÁ",
                    },
                ],
            }
            sb_path = proj / "storyboard.json"
            sb_path.write_text(json.dumps(sb, ensure_ascii=False, indent=2), encoding="utf-8")
            hf_dir = cm.compile_project(sb_path)
            html_txt = (hf_dir / "index.html").read_text(encoding="utf-8")

            self.assertIn('window.__timelines["main"] = tl;', html_txt)
            self.assertIn("top: 366px; width: 880px; height: 910px;", html_txt)
            self.assertIn("#FFFDF7", html_txt)
            self.assertIn("#D98A1A", html_txt)
            self.assertNotIn("progress-track", html_txt)
            self.assertNotIn("vh-safe-logo", html_txt)
            self.assertNotIn("bgm", html_txt.lower())
            self.assertNotIn("Gỡ việc cho người nhiều vai", html_txt)
            self.assertNotIn("\u2014", html_txt)

    def test_compile_reel_hybrid_maz_all_5_layouts_and_effects(self):
        import tempfile
        import compile_reel_hybrid_maz as chm

        with tempfile.TemporaryDirectory() as tmp:
            proj = Path(tmp) / "demo_hybrid_v3"
            for sub in ("assets/video", "assets/audio", "assets/screens", "assets/bg"):
                (proj / sub).mkdir(parents=True, exist_ok=True)
            (proj / "assets/video/aroll.mp4").write_bytes(b"fake-mp4")
            (proj / "assets/audio/voice.wav").write_bytes(b"RIFF0000WAVE")
            (proj / "assets/screens/s1.png").write_bytes(b"\x89PNG\r\n\x1a\n")
            (proj / "assets/bg/bg1.jpg").write_bytes(b"\xff\xd8\xff\xd9")

            sb = {
                "meta": {
                    "title": "Demo Hybrid Maz v3",
                    "brand_name": "Võ Hằng · Mẹ Xanh Lá",
                    "duration_sec": 24.0,
                    "speaker_video_file": "assets/video/aroll.mp4",
                    "speaker_video_duration_sec": 22.0,
                    "room_bg_file": "assets/bg/bg1.jpg",
                    "voiceover_file": "assets/audio/voice.wav",
                    "voiceover_start_sec": 0.0,
                    "voiceover_duration_sec": 22.0,
                    "speaker_window_compact": True,
                },
                "scenes": [
                    {
                        "id": "sc1", "visual_type": "hero_full", "start": 0.0, "duration": 4.0,
                        "hook_overlay": {"top_line": "Ghi chi tiêu", "accent_line": "vẫn mù mờ?", "duration": 3.5},
                        "punch_in": {"at_offset_sec": 2.0, "scale": 1.08},
                        "subtitles": [{"start": 0.0, "duration": 3.5, "text": "Mình làm [[kế toán]]."}],
                    },
                    {
                        "id": "sc2", "visual_type": "chapter_reveal", "start": 4.0, "duration": 2.5,
                        "chapter_num": "MỤC 01", "editorial_title": "Mở [[Dashboard]]",
                        "screen_file": "assets/screens/s1.png",
                        "subtitles": [{"start": 4.0, "duration": 2.4, "text": "Mở [[Dashboard]]."}],
                    },
                    {
                        "id": "sc3", "visual_type": "split_screen", "start": 6.5, "duration": 5.0,
                        "editorial_title": "Nhìn [[1 · 3 · 5 năm]]", "demo_badge": "BẢN DEMO · SỐ LIỆU MINH HỌA",
                        "screen_file": "assets/screens/s1.png", "contain_mode": True,
                        "subtitles": [{"start": 6.5, "duration": 4.5, "text": "Nhìn [[3 năm]]."}],
                    },
                    {
                        "id": "sc4", "visual_type": "screen_focus", "start": 11.5, "duration": 6.5,
                        "step_badge": "BƯỚC 02", "editorial_title": "Bấm [[Chạy]]",
                        "demo_badge": "BẢN DEMO · SỐ LIỆU MINH HỌA",
                        "screen_file": "assets/screens/s1.png", "contain_mode": True,
                        "cursor_click": {"x": 420, "y": 240, "at_offset_sec": 1.2},
                        "subtitles": [{"start": 11.5, "duration": 6.0, "text": "Bấm [[Chạy]]."}],
                    },
                    {
                        "id": "sc5", "visual_type": "brand_signature_outro", "start": 18.0, "duration": 6.0,
                        "save_label": "LƯU VIDEO", "saved_label": "ĐÃ LƯU",
                    },
                ],
            }
            sb_path = proj / "storyboard.json"
            sb_path.write_text(json.dumps(sb, ensure_ascii=False, indent=2), encoding="utf-8")
            hf_dir = chm.compile_project(sb_path)
            html_txt = (hf_dir / "index.html").read_text(encoding="utf-8")

            self.assertIn("hook-title-box", html_txt)
            self.assertIn("chapter-preview-card", html_txt)
            self.assertIn("speaker-window-frame is-compact", html_txt)
            self.assertIn("focus-stage", html_txt)
            self.assertIn("BẢN DEMO · SỐ LIỆU MINH HỌA", html_txt)
            self.assertIn("stage-cursor", html_txt)
            self.assertIn("soft_pop.wav", html_txt)
            self.assertIn("sub-pos-focus", html_txt)
            self.assertTrue((hf_dir / "assets/sfx/soft_pop.wav").exists())
            self.assertNotIn("bgm", html_txt.lower())
            self.assertNotIn("\u2014", html_txt)

    def test_compile_reel_hybrid_maz_warm_stone_mau_b_and_outro_3a(self):
        import tempfile
        import compile_reel_hybrid_maz as chm
        from PIL import Image

        with tempfile.TemporaryDirectory() as tmp:
            proj = Path(tmp) / "demo_warm_stone"
            for sub in ("assets/video", "assets/audio", "assets/screens"):
                (proj / sub).mkdir(parents=True, exist_ok=True)
            (proj / "assets/video/aroll.mp4").write_bytes(b"fake-mp4")
            (proj / "assets/audio/voice.wav").write_bytes(b"RIFF0000WAVE")
            Image.new("RGB", (817, 457), (255, 255, 255)).save(proj / "assets/screens/dash.png")

            sb = {
                "meta": {
                    "title": "Demo Warm Stone Mau B",
                    "brand_name": "Võ Hằng · Mẹ Xanh Lá",
                    "duration_sec": 18.0,
                    "theme": "warm_stone",
                    "speaker_window_mode": "balanced",
                    "speaker_video_file": "assets/video/aroll.mp4",
                    "speaker_video_duration_sec": 16.0,
                    "voiceover_file": "assets/audio/voice.wav",
                    "voiceover_start_sec": 0.0,
                    "voiceover_duration_sec": 16.0,
                },
                "scenes": [
                    {
                        "id": "sc1", "visual_type": "split_screen", "start": 0.0, "duration": 6.0,
                        "editorial_title": "Nhìn [[1 · 3 · 5 năm]]",
                        "demo_badge": "* Số liệu minh họa (bản demo)",
                        "screen_file": "assets/screens/dash.png",
                        "subtitles": [{"start": 0.0, "duration": 5.0, "text": "Nhìn [[3 năm]]."}],
                    },
                    {
                        "id": "sc2", "visual_type": "screen_focus", "start": 6.0, "duration": 6.0,
                        "step_badge": "BƯỚC 01",
                        "editorial_title": "Nối sang [[Dashboard tự nhảy]]",
                        "demo_badge": "* Số liệu minh họa (bản demo)",
                        "focus_meta": "Tổng Thu · Tổng Chi · % Tích lũy",
                        "screen_file": "assets/screens/dash.png",
                        "subtitles": [{"start": 6.0, "duration": 5.0, "text": "Tự nhảy [[chính xác]]."}],
                    },
                    {
                        "id": "sc3", "visual_type": "brand_signature_outro", "start": 12.0, "duration": 6.0,
                        "save_label": "LƯU VIDEO", "saved_label": "ĐÃ LƯU",
                    },
                ],
            }
            sb_path = proj / "storyboard.json"
            sb_path.write_text(json.dumps(sb, ensure_ascii=False, indent=2), encoding="utf-8")
            hf_dir = chm.compile_project(sb_path)
            html_txt = (hf_dir / "index.html").read_text(encoding="utf-8")

            self.assertIn('class="theme-warm-stone"', html_txt)
            self.assertIn("#E4DDD0", html_txt)
            self.assertIn("speaker-window-frame is-balanced", html_txt)
            self.assertIn("stone-demo-cap", html_txt)
            self.assertIn("stone-focus-meta", html_txt)
            self.assertIn("width:972px;height:544px;", html_txt)
            self.assertIn("width:996px;height:557px;", html_txt)
            self.assertNotIn('<div class="forest-grid"></div>', html_txt)
            self.assertNotIn('class="sig-wm-bg"', html_txt)
            self.assertNotIn("bgm", html_txt.lower())
            self.assertNotIn("\u2014", html_txt)

    def test_compile_reel_hybrid_maz_watercolor_paper_2_and_web_sync(self):
        import tempfile
        import compile_reel_hybrid_maz as chm
        from PIL import Image

        with tempfile.TemporaryDirectory() as tmp:
            proj = Path(tmp) / "demo_wc2"
            for sub in ("assets/video", "assets/audio", "assets/screens"):
                (proj / sub).mkdir(parents=True, exist_ok=True)
            (proj / "assets/video/aroll.mp4").write_bytes(b"fake-mp4")
            (proj / "assets/audio/voice.wav").write_bytes(b"RIFF0000WAVE")
            Image.new("RGB", (817, 457), (255, 255, 255)).save(proj / "assets/screens/dash.png")

            sb = {
                "meta": {
                    "title": "Demo Watercolor 2 Web Sync",
                    "brand_name": "Võ Hằng · Mẹ Xanh Lá",
                    "duration_sec": 18.0,
                    "theme": "watercolor_paper",
                    "speaker_window_mode": "balanced",
                    "speaker_video_file": "assets/video/aroll.mp4",
                    "speaker_video_duration_sec": 16.0,
                    "voiceover_file": "assets/audio/voice.wav",
                    "voiceover_start_sec": 0.0,
                    "voiceover_duration_sec": 16.0,
                },
                "scenes": [
                    {
                        "id": "sc1", "visual_type": "split_screen", "start": 0.0, "duration": 6.0,
                        "editorial_title": "Hãy nhìn [[1 · 3 · 5 năm]]",
                        "demo_badge": "* Số liệu minh họa (bản demo)",
                        "screen_file": "assets/screens/dash.png",
                        "subtitles": [{"start": 0.0, "duration": 5.0, "text": "Nhìn [[3 năm]]."}],
                    },
                    {
                        "id": "sc2", "visual_type": "screen_focus", "start": 6.0, "duration": 6.0,
                        "step_badge": "BƯỚC 01",
                        "editorial_title": "Nối sang [[Dashboard tự nhảy]]",
                        "focus_meta": "Tổng Thu · Tổng Chi",
                        "screen_file": "assets/screens/dash.png",
                        "subtitles": [{"start": 6.0, "duration": 5.0, "text": "Tự nhảy [[chính xác]]."}],
                    },
                    {
                        "id": "sc3", "visual_type": "brand_signature_outro", "start": 12.0, "duration": 6.0,
                        "save_label": "LƯU VIDEO", "saved_label": "ĐÃ LƯU", "domain": "byvohang.com",
                    },
                ],
            }
            sb_path = proj / "storyboard.json"
            sb_path.write_text(json.dumps(sb, ensure_ascii=False, indent=2), encoding="utf-8")
            hf_dir = chm.compile_project(sb_path)
            html_txt = (hf_dir / "index.html").read_text(encoding="utf-8")

            self.assertIn("theme-watercolor", html_txt)
            self.assertIn("paper_watercolor_sage_wash.png", html_txt)
            self.assertIn("vohang-logo-circle-v2.png", html_txt)
            self.assertIn('font-family: "Mali"', html_txt)
            self.assertIn("#1F3A2E", html_txt)
            self.assertIn("#A84F2F", html_txt)
            self.assertIn("wc-vo-stack", html_txt)
            self.assertIn("byvohang.com", html_txt)
            self.assertTrue((hf_dir / "assets/bg/paper_watercolor_sage_wash.png").exists())
            self.assertTrue((hf_dir / "assets/brand/vohang-logo-circle-v2.png").exists())
            self.assertNotIn("bgm", html_txt.lower())
            self.assertNotIn("\u2014", html_txt)

    def test_compile_reel_hybrid_maz_torn_card_paper_flick_and_reels_double_safe(self):
        import tempfile
        import compile_reel_hybrid_maz as chm
        from PIL import Image

        with tempfile.TemporaryDirectory() as tmp:
            proj = Path(tmp) / "demo_tap5_features"
            for sub in ("assets/video", "assets/audio", "assets/screens"):
                (proj / sub).mkdir(parents=True, exist_ok=True)
            (proj / "assets/video/aroll.mp4").write_bytes(b"fake-mp4")
            (proj / "assets/audio/voice.wav").write_bytes(b"RIFF0000WAVE")
            Image.new("RGBA", (1840, 620), (255, 255, 255, 0)).save(proj / "assets/screens/cmt.png")
            Image.new("RGBA", (1944, 1100), (255, 255, 255, 0)).save(proj / "assets/screens/giayxe.png")

            sb = {
                "meta": {
                    "title": "Demo Tap 5 Torn Card + Paper Flick + Double Safe",
                    "brand_name": "Võ Hằng · Mẹ Xanh Lá",
                    "duration_sec": 18.0,
                    "theme": "watercolor_paper",
                    "speaker_window_mode": "balanced",
                    "subtitle_lift_mode": "reels_double_safe",
                    "speaker_video_file": "assets/video/aroll.mp4",
                    "speaker_video_duration_sec": 16.0,
                    "voiceover_file": "assets/audio/voice.wav",
                    "voiceover_start_sec": 0.0,
                    "voiceover_duration_sec": 16.0,
                },
                "scenes": [
                    {
                        "id": "sc1", "visual_type": "hero_full", "start": 0.0, "duration": 6.0,
                        "torn_question_card": {
                            "image": "assets/screens/cmt.png",
                            "at_offset_sec": 1.5,
                            "duration": 4.5,
                            "top_px": 86,
                        },
                        "subtitles": [{"start": 0.0, "duration": 5.0, "text": "Câu hỏi [[thật]]."}],
                    },
                    {
                        "id": "sc2", "visual_type": "split_screen", "start": 6.0, "duration": 6.0,
                        "editorial_title": "2 cách trên [[1 bảng]]",
                        "screen_file": "assets/screens/giayxe.png",
                        "seamless_paper": True,
                        "sfx_type": "paper_flick",
                        "click_sfx": True,
                        "subtitles": [{"start": 6.0, "duration": 5.0, "text": "Tách bạch [[2 cách]]."}],
                    },
                    {
                        "id": "sc3", "visual_type": "brand_signature_outro", "start": 12.0, "duration": 6.0,
                        "save_label": "LƯU VIDEO", "saved_label": "ĐÃ LƯU", "domain": "byvohang.com",
                    },
                ],
            }
            sb_path = proj / "storyboard.json"
            sb_path.write_text(json.dumps(sb, ensure_ascii=False, indent=2), encoding="utf-8")
            hf_dir = chm.compile_project(sb_path)
            html_txt = (hf_dir / "index.html").read_text(encoding="utf-8")

            self.assertIn("sub-lift-safe", html_txt)
            self.assertIn("paper_flick.wav", html_txt)
            self.assertIn("torn-q-card", html_txt)
            self.assertIn("assets/screens/cmt.png", html_txt)
            self.assertIn("is-seamless-paper", html_txt)
            self.assertTrue((hf_dir / "assets/sfx/paper_flick.wav").exists())
            self.assertTrue((hf_dir / "assets/screens/cmt.png").exists())
            self.assertNotIn("bgm", html_txt.lower())
            self.assertNotIn("\u2014", html_txt)

    def test_audit_rough_cut_detects_hidden_repeats_and_phrase_dups(self):
        import audit_rough_cut as arc

        sample_words = [
            {"word": "Mình", "start": 8.10, "end": 8.32},
            {"word": "vừa", "start": 8.32, "end": 8.68},
            {"word": "dựng", "start": 8.68, "end": 9.82},  # 1.14s stretched repeat risk
            {"word": "thử", "start": 9.82, "end": 10.00},
            {"word": "Bạn", "start": 63.04, "end": 63.20},
            {"word": "muốn", "start": 63.20, "end": 63.36},
            {"word": "dùng", "start": 63.36, "end": 63.52},
            {"word": "Bạn", "start": 63.60, "end": 63.76},
            {"word": "muốn", "start": 63.76, "end": 63.92},
            {"word": "dùng", "start": 63.92, "end": 64.08},
        ]
        flags = arc.detect_word_anomalies(sample_words, max_syllable_sec=0.45)
        types = {f["type"] for f in flags}
        self.assertIn("long_word_hidden_repeat_risk", types)
        self.assertIn("consecutive_phrase_repeat", types)


if __name__ == "__main__":
    unittest.main()
