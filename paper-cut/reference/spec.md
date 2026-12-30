# Kịch bản JSON cho video paper cut — tra cứu

Một file JSON = một video. Lệnh chạy:

```bash
python3 engine/reel.py work/my.json work/out/my.mp4 --stills 1.5,6,10,16   # ảnh tĩnh để soát
python3 engine/reel.py work/my.json work/out/my.mp4                         # render thật
```

Các dòng `//` trong ví dụ dưới chỉ là chú thích. Khi viết JSON thật thì bỏ đi.

## Cấu trúc gốc

```json
{
  "size": [1080, 1920], "fps": 30,
  "paper_theme": "pastel",          // pastel | classic (cam - vàng - đen như reel Nhật gốc)
  "stop": 8,                        // stop-motion: mọi phần tử nhảy khung 8 lần/giây (0 = mượt)
  "music": {"bpm": 100, "mood": "bright", "volume": 0.28, "sfx_volume": 0.55},
  "talking": { ... },               // người nói, xem cuối file
  "scenes": [ { ... } ]
}
```

`mood`: `cute` | `bright` | `dreamy`. Nhạc và SFX tự tổng hợp, nhạc tự hạ xuống khi có giọng người.

## Cảnh

```json
{"duration": 4.7, "zoom": 0, "transition": "cut",
 "background": {"kind": "swirl"},
 "elements": [ ... ]}
```

- Mỗi đoạn lời nói nên là một cảnh. Tổng `duration` các cảnh = độ dài video sau khi cắt (in ra khi render: "edited clip").
- Video paper cut dùng `transition: "cut"` (đổi cảnh ngắt thẳng) và `zoom: 0`.

`background.kind`:

| kind | Trông như | Tham số |
|---|---|---|
| `mat` | thảm cắt giấy có lưới và thước | — |
| `swirl` | giấy màu có vòng xoáy kẻ tay | `color`, `line` (hex) |
| `crumpled` | giấy kraft nhàu | — |
| `kraft`, `ruled`, `dots`, `stripes`, `grid` | các nền khác của bộ máy | `band`, `band_y`, `band_h` |

Màu nền theo `paper_theme`.
- **pastel:** thảm bạc hà, xoáy hồng, giấy đào.
- **classic:** thảm xanh rêu, xoáy vàng, kraft nâu.

Đổi màu xoáy từng cảnh: `{"kind": "swirl", "color": "#CFE6F8", "line": "#7FB3DE"}`.

## Phần tử chung

| Khoá | Ý nghĩa |
|---|---|
| `type` | `title`, `paper`, `tag`, `confetti`, `image`, `bubble`, `caption`, `shape` |
| `at` | tâm `[x, y]` (pixel, khung 1080x1920) |
| `start`, `end` | giây tính từ đầu cảnh |
| `in` | `pop` (bật), `stamp` (đóng dấu), `slide-left/right/up/down`, `drop`, `fade`, `spin`, `none` |
| `idle` | **`boil`** (rung nhẹ kiểu giấy được tay di chuyển; dùng cho mọi thứ), `float`, `pulse`, `wiggle`, `bob` |
| `rotate`, `scale` | xoay nghiêng 3–10° cho tự nhiên |
| `sfx` | `auto` / `none` / tên SFX |
| `distance` | quãng trượt cho `slide-*` |

## `title`: chữ to

```json
{"type": "title", "text": "3 kiểu làm video", "size": 108, "max_w": 960,
 "color": "#FFFFFF", "stroke": "#5B4A6E", "font": "heavy", "at": [540, 240], "in": "pop", "idle": "boil"}
```

Cặp màu gợi ý:

| Theme | Chữ chính | Chữ nhấn |
|---|---|---|
| pastel | trắng, viền `#5B4A6E` | hồng `#F59DBE` / `#F27BA5`, viền trắng |
| classic | trắng, viền `#2B2B2E` | vàng `#F6CE4B` hoặc cam `#F07B2C`, viền `#2B2B2E` |

## `paper`: đồ vật cắt giấy (vẽ bằng code)

```json
{"type": "paper", "kind": "laptop", "size": 300, "at": [540, 800], "rotate": -6, "in": "pop", "idle": "boil"}
```

`kind`: `laptop`, `clapper`, `phone`, `mic`, `camera`, `book`, `magnifier`, `chart`, `papers` (xấp giấy, đổi `seed` để khác dáng), `bulb`, `megaphone`, `trophy`, `check`, `cross`, `arrow` (xoay `rotate` để đổi hướng: -90 = chỉ xuống), `plane`, `flower`, `question`, `exclaim`, `heart`, `star`, `calendar`, `clock`, `coin`, `target`, `pencil`, `note` (giấy note, dùng `label` + `color`).

- Giấy note có chữ: `{"type": "paper", "kind": "note", "label": "format #1", "color": "#FFE3A3", "size": 240}`.
- Đồ vật nào chưa có: dùng phần tử `image` với PNG nền trong (người dùng gửi, hoặc tạo bằng công cụ tạo ảnh). Gợi ý prompt: "paper cut-out collage style, flat paper texture, white die-cut border, transparent background, <vật>".

## `tag`: dải giấy xé có chữ

```json
{"type": "tag", "text": "talking head", "size": 40, "color": "#FFFFFF", "at": [215, 860], "rotate": -3}
```

## `confetti`

```json
{"type": "confetti", "at": [540, 700], "start": 5.4, "end": 6, "count": 18, "colors": ["#F7B8CF", "#A8D3F2", "#FFE3A3"]}
```

## Khối `talking`: người nói được cắt khỏi nền

```json
"talking": {
  "layout": "cutout",
  "video": "raw.mov",
  "cuts": [[0, 2.36], [7.92, 10.0], [12.68, 25.46], [43.82, 46.85]],
  "speed": 1.0,
  "person": {"cut_y": 0.74, "border": 16},
  "person_keys": [[0, 540, 1930, 0.95, 960], [2.36, 540, 1905, 0.62, 1235]],
  "captions": {"words": "words.json", "style": "box", "chunk": 4, "size": 56,
               "box": "#FFD3E2", "hl_color": "#D6457E", "highlight": ["format", "win"]}
}
```

- **`cuts`:** các đoạn giữ lại, tính theo giây video **gốc**, nối liền nhau thành jump cut. `speed` 1.0–1.1.
- **Lần render đầu:** bộ máy tự cắt clip và tách người khỏi nền ở **mọi khung hình** (khoảng 0.5–1 giây/khung, video 20 giây mất 5–10 phút). Kết quả lưu cạnh file JSON (`<tên>_edit_<mã>.mkv`, `<tên>_masks_<mã>.npy`). Những lần render sau dùng lại, chỉ mất 2–3 phút. Đổi `cuts`/`speed` thì phải tách lại.
- **`person.cut_y`:** cắt ngang người ở tỉ lệ chiều cao khung (0.74 = bỏ phần dưới, thường là chân/chăn). `border` là độ dày viền giấy trắng.
- **`person_keys`:** danh sách `[giây, x tâm, đáy, tỉ lệ, y phụ đề]`, đổi tức thì tại mỗi mốc.
  - Hook / CTA: người to (0.9–0.95, đáy 1930, phụ đề y ≈ 960–1010).
  - Cảnh minh hoạ: người nhỏ (0.55–0.62, đáy 1905, phụ đề y ≈ 1235–1265).
  - Đặt lệch phải (x 770) khi đồ vật nằm bên trái.
- **`captions`:**
  - `style: "box"` cho phụ đề hộp màu chữ đậm.
  - `words` là file từ `engine/transcribe.py`, thời gian theo video gốc.
  - Từ trong `highlight` được tô `hl_color` khi đang nói tới.
- **Đổi giờ gốc sang giờ trong video đã cắt:** giờ_mới = (tổng độ dài các cut đứng trước + (giờ_gốc − đầu_cut)) ÷ speed. Dùng để cho đồ vật bật ra **đúng chữ** người nói nhắc tới.
