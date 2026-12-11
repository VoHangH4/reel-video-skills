/**
 * Tập 3 + Tập 4 (Bản hợp nhất) — Web App Nhập Thu Chi 3 Giây nối thẳng NKC_Demo -> Dashboard
 * Hỗ trợ đủ 4 loại giao dịch: CHI, THU, TRÍCH QUỸ, ĐẦU TƯ.
 * Khi bấm Lưu trên điện thoại:
 * - Tự động ghi đúng 7 cột (Ngày | Tháng | Loại GD | Danh mục | Nội dung | Số tiền | Tài khoản) vào sheet "NKC_Demo"
 * - Giữ định dạng văn bản "@" cho cột Ngày & Tháng để công thức SUMIFS trên sheet "Dashboard" tự cập nhật ngay lập tức.
 */
function doGet() {
  return HtmlService.createHtmlOutput(taoGiaoDienHtml())
    .setTitle("Sổ Thu Chi Nhanh")
    .addMetaTag("viewport", "width=device-width, initial-scale=1");
}

function laySheetNKC() {
  const ss = SpreadsheetApp.getActiveSpreadsheet();
  let sheet = ss.getSheetByName("NKC_Demo");
  if (!sheet) {
    sheet = ss.insertSheet("NKC_Demo");
    sheet.appendRow(["Ngày", "Tháng", "Loại GD", "Danh mục", "Nội dung", "Số tiền", "Tài khoản"]);
  }
  return sheet;
}

function themGiaoDich(loaiGD, danhMuc, noiDung, soTien, taiKhoan) {
  const sheet = laySheetNKC();
  const now = new Date();
  const ngay = Utilities.formatDate(now, "GMT+7", "dd/MM/yyyy");
  const thang = Utilities.formatDate(now, "GMT+7", "MM/yyyy");
  const tien = Number(String(soTien).replace(/[^\d]/g, "")) || 0;

  const nextRow = sheet.getLastRow() + 1;
  sheet.getRange(nextRow, 1, 1, 2).setNumberFormat("@");
  sheet.getRange(nextRow, 1, 1, 7).setValues([[
    ngay,
    thang,
    String(loaiGD || "CHI"),
    String(danhMuc || "Chi tiêu thiết yếu"),
    String(noiDung || "").trim(),
    tien,
    String(taiKhoan || "Ngân hàng")
  ]]);
  sheet.getRange(nextRow, 6).setNumberFormat("#,##0");
  return layDuLieu();
}

function layDuLieu() {
  const sheet = laySheetNKC();
  const lastRow = sheet.getLastRow();
  if (lastRow <= 1) {
    return { tongThu: 0, tongChi: 0, ganNhat: [] };
  }
  const rows = sheet.getRange(2, 1, lastRow - 1, 7).getDisplayValues();
  const thangNay = Utilities.formatDate(new Date(), "GMT+7", "MM/yyyy");
  let tongThu = 0;
  let tongChi = 0;
  for (let i = 0; i < rows.length; i++) {
    const th = String(rows[i][1] || "").trim();
    const loai = String(rows[i][2] || "").trim().toUpperCase();
    const tien = Number(String(rows[i][5] || "0").replace(/[^\d]/g, "")) || 0;
    if (th === thangNay) {
      if (loai === "THU") tongThu += tien;
      else if (loai === "CHI") tongChi += tien;
    }
  }
  const ganNhat = rows.slice(-5).reverse().map(function (r) {
    return {
      ngay: r[0],
      loaiGD: r[2],
      danhMuc: r[3],
      noiDung: r[4],
      soTien: Number(String(r[5] || "0").replace(/[^\d]/g, "")) || 0,
      taiKhoan: r[6]
    };
  });
  return { tongThu: tongThu, tongChi: tongChi, ganNhat: ganNhat };
}

function taoGiaoDienHtml() {
  return `<!doctype html>
<html lang="vi">
<head>
<meta charset="UTF-8" />
<style>
  * { box-sizing: border-box; font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif; }
  body { margin: 0; padding: 14px; background: #FAF5E8; color: #13221C; }
  .wrap { max-width: 430px; margin: 0 auto; }
  .sum-grid { display: grid; grid-template-columns: 1fr 1fr; gap: 10px; margin-bottom: 12px; }
  .sum-card { background: #1A4D38; color: #FFFDF7; border-radius: 16px; padding: 14px 16px; box-shadow: 0 6px 16px rgba(26,77,56,0.16); }
  .sum-card.is-chi { background: #22382E; }
  .sum-lbl { font-size: 11px; opacity: 0.85; letter-spacing: 0.3px; }
  .sum-val { font-size: 20px; font-weight: 800; margin-top: 4px; color: #F7C97E; }
  .card { background: #FFFDF7; border-radius: 18px; padding: 16px; margin-bottom: 12px; box-shadow: 0 6px 18px rgba(19,34,28,0.06); }
  .card h3 { margin: 0 0 12px; font-size: 15px; color: #1E563F; }
  .tabs { display: grid; grid-template-columns: repeat(4, 1fr); gap: 6px; margin-bottom: 12px; }
  .tab { padding: 9px 4px; border-radius: 10px; border: 1.5px solid #E4DEC9; background: #FFF; color: #4A5D52; font-size: 12px; font-weight: 700; text-align: center; cursor: pointer; }
  .tab.active { background: #1A4D38; color: #FFFDF7; border-color: #1A4D38; }
  label { display: block; font-size: 12px; font-weight: 600; margin-bottom: 4px; color: #4A5D52; }
  input, select { width: 100%; padding: 11px 12px; border: 1.5px solid #E4DEC9; border-radius: 11px; font-size: 14px; margin-bottom: 10px; background: #FFF; color: #13221C; }
  input:focus, select:focus { outline: none; border-color: #D98A1A; }
  button.save-btn { width: 100%; padding: 13px; border: 0; border-radius: 12px; background: #D98A1A; color: #FFF; font-size: 15px; font-weight: 700; cursor: pointer; }
  button.save-btn:disabled { opacity: 0.6; }
  .msg { font-size: 13px; color: #1A4D38; margin-top: 8px; text-align: center; min-height: 18px; font-weight: 600; }
  .item { display: flex; justify-content: space-between; align-items: center; padding: 9px 0; border-bottom: 1px solid #F0EAD8; }
  .item:last-child { border-bottom: 0; }
  .item-title { font-size: 14px; font-weight: 600; color: #13221C; }
  .item-sub { font-size: 11px; color: #6B7B72; margin-top: 2px; }
  .item-amt { font-size: 14px; font-weight: 700; color: #1A4D38; white-space: nowrap; }
  .item-amt.chi { color: #B9382E; }
</style>
</head>
<body>
<div class="wrap">
  <div class="sum-grid">
    <div class="sum-card"><div class="sum-lbl">THU THÁNG NÀY</div><div id="tongThu" class="sum-val">0 đ</div></div>
    <div class="sum-card is-chi"><div class="sum-lbl">CHI THÁNG NÀY</div><div id="tongChi" class="sum-val">0 đ</div></div>
  </div>
  <div class="card">
    <h3>Ghi nhanh giao dịch (3 giây)</h3>
    <div class="tabs">
      <div class="tab active" onclick="chonLoai('CHI', this)">CHI</div>
      <div class="tab" onclick="chonLoai('THU', this)">THU</div>
      <div class="tab" onclick="chonLoai('TRÍCH QUỸ', this)">TRÍCH QUỸ</div>
      <div class="tab" onclick="chonLoai('ĐẦU TƯ', this)">ĐẦU TƯ</div>
    </div>
    <label>Nội dung</label>
    <input id="nd" type="text" placeholder="Ví dụ: Đi chợ sáng, lương tháng..." />
    <label>Số tiền (VNĐ)</label>
    <input id="st" type="number" inputmode="numeric" placeholder="Ví dụ: 185000" />
    <label>Danh mục</label>
    <select id="dm">
      <option>Chi tiêu thiết yếu</option>
      <option>Lương & Thu nhập</option>
      <option>Tích lũy / Quỹ</option>
      <option>Đầu tư / Tài sản</option>
    </select>
    <label>Tài khoản / Nguồn</label>
    <select id="tk">
      <option>Ngân hàng</option>
      <option>Tiết kiệm</option>
      <option>Vàng</option>
      <option>Cổ phiếu / Quỹ mở</option>
    </select>
    <button id="btn" class="save-btn" onclick="luu()">Lưu vào NKC &amp; Dashboard</button>
    <div id="msg" class="msg"></div>
  </div>
  <div class="card">
    <h3>5 giao dịch gần nhất</h3>
    <div id="ds"><div class="item-sub">Đang tải dữ liệu...</div></div>
  </div>
</div>
<script>
  var loaiHienTai = "CHI";
  var mapDM = { "CHI": "Chi tiêu thiết yếu", "THU": "Lương & Thu nhập", "TRÍCH QUỸ": "Tích lũy / Quỹ", "ĐẦU TƯ": "Đầu tư / Tài sản" };
  function chonLoai(loai, el) {
    loaiHienTai = loai;
    document.querySelectorAll(".tab").forEach(function(t){ t.classList.remove("active"); });
    el.classList.add("active");
    if (mapDM[loai]) document.getElementById("dm").value = mapDM[loai];
  }
  function fmt(n) { return Number(n || 0).toLocaleString("vi-VN") + " đ"; }
  function render(data) {
    document.getElementById("tongThu").textContent = fmt(data.tongThu);
    document.getElementById("tongChi").textContent = fmt(data.tongChi);
    var box = document.getElementById("ds");
    if (!data.ganNhat || data.ganNhat.length === 0) {
      box.innerHTML = '<div class="item-sub">Chưa có giao dịch nào.</div>';
      return;
    }
    box.innerHTML = data.ganNhat.map(function(x) {
      var cls = x.loaiGD === "CHI" ? "item-amt chi" : "item-amt";
      return '<div class="item"><div><div class="item-title">' + x.noiDung +
        '</div><div class="item-sub">' + x.loaiGD + ' · ' + x.taiKhoan + ' · ' + x.ngay +
        '</div></div><div class="' + cls + '">' + fmt(x.soTien) + '</div></div>';
    }).join("");
  }
  function luu() {
    var nd = document.getElementById("nd").value.trim();
    var st = document.getElementById("st").value.trim();
    var dm = document.getElementById("dm").value;
    var tk = document.getElementById("tk").value;
    if (!nd || !st) { document.getElementById("msg").textContent = "Bạn điền đủ nội dung và số tiền nhé!"; return; }
    var btn = document.getElementById("btn");
    btn.disabled = true; btn.textContent = "Đang lưu...";
    google.script.run.withSuccessHandler(function(data) {
      render(data);
      document.getElementById("nd").value = "";
      document.getElementById("st").value = "";
      document.getElementById("msg").textContent = "Đã lưu vào NKC & tự cập nhật Dashboard!";
      btn.disabled = false; btn.textContent = "Lưu vào NKC & Dashboard";
    }).withFailureHandler(function(err) {
      document.getElementById("msg").textContent = "Lỗi: " + err.message;
      btn.disabled = false; btn.textContent = "Lưu vào NKC & Dashboard";
    }).themGiaoDich(loaiHienTai, dm, nd, st, tk);
  }
  google.script.run.withSuccessHandler(render).layDuLieu();
</script>
</body>
</html>`;
}
