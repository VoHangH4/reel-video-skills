function doGet() {
  return HtmlService.createHtmlOutput(taoGiaoDienHtml())
    .setTitle("Sổ Chi Tiêu Nhanh")
    .addMetaTag("viewport", "width=device-width, initial-scale=1");
}

function laySheetChiTieu() {
  const ss = SpreadsheetApp.getActiveSpreadsheet();
  let sheet = ss.getSheetByName("ChiTieu");
  if (!sheet) {
    sheet = ss.getSheets()[0];
    sheet.setName("ChiTieu");
  }
  if (sheet.getLastRow() === 0) {
    sheet.appendRow(["Ngày", "Nội dung", "Số tiền", "Danh mục"]);
  }
  return sheet;
}

function themChiTieu(noiDung, soTien, danhMuc) {
  const sheet = laySheetChiTieu();
  const ngay = Utilities.formatDate(new Date(), "GMT+7", "dd/MM/yyyy HH:mm");
  const tien = Number(String(soTien).replace(/[^\d]/g, "")) || 0;
  sheet.appendRow([ngay, String(noiDung).trim(), tien, danhMuc]);
  return layDuLieu();
}

function layDuLieu() {
  const sheet = laySheetChiTieu();
  const lastRow = sheet.getLastRow();
  if (lastRow <= 1) {
    return { tongThang: 0, ganNhat: [] };
  }
  const rows = sheet.getRange(2, 1, lastRow - 1, 4).getValues();
  const thangNay = Utilities.formatDate(new Date(), "GMT+7", "MM/yyyy");
  let tongThang = 0;
  for (let i = 0; i < rows.length; i++) {
    const ngayStr = String(rows[i][0] || "");
    const tien = Number(rows[i][2]) || 0;
    if (ngayStr.indexOf(thangNay) !== -1) {
      tongThang += tien;
    }
  }
  const ganNhat = rows.slice(-5).reverse().map(function (r) {
    return {
      ngay: String(r[0] || "").split(" ")[0],
      noiDung: String(r[1] || ""),
      soTien: Number(r[2]) || 0,
      danhMuc: String(r[3] || "")
    };
  });
  return { tongThang: tongThang, ganNhat: ganNhat };
}

function taoGiaoDienHtml() {
  return `<!doctype html>
<html lang="vi">
<head>
<meta charset="UTF-8" />
<style>
  * { box-sizing: border-box; font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif; }
  body { margin: 0; padding: 16px; background: #FAF5E8; color: #13221C; }
  .wrap { max-width: 420px; margin: 0 auto; }
  .sum-card { background: #1A4D38; color: #FFFDF7; border-radius: 18px; padding: 18px 20px; margin-bottom: 14px; box-shadow: 0 8px 20px rgba(26,77,56,0.16); }
  .sum-lbl { font-size: 13px; opacity: 0.85; letter-spacing: 0.3px; }
  .sum-val { font-size: 28px; font-weight: 800; margin-top: 4px; color: #F7C97E; }
  .card { background: #FFFDF7; border-radius: 18px; padding: 18px; margin-bottom: 14px; box-shadow: 0 6px 18px rgba(19,34,28,0.06); }
  .card h3 { margin: 0 0 12px; font-size: 15px; color: #1E563F; }
  label { display: block; font-size: 13px; font-weight: 600; margin-bottom: 5px; color: #4A5D52; }
  input, select { width: 100%; padding: 12px 13px; border: 1.5px solid #E4DEC9; border-radius: 12px; font-size: 15px; margin-bottom: 12px; background: #FFFFFF; color: #13221C; }
  input:focus, select:focus { outline: none; border-color: #D98A1A; }
  button { width: 100%; padding: 13px; border: 0; border-radius: 12px; background: #D98A1A; color: #FFFFFF; font-size: 15px; font-weight: 700; cursor: pointer; }
  button:disabled { opacity: 0.6; }
  .msg { font-size: 13px; color: #1A4D38; margin-top: 8px; text-align: center; min-height: 18px; font-weight: 600; }
  .item { display: flex; justify-content: space-between; align-items: center; padding: 10px 0; border-bottom: 1px solid #F0EAD8; }
  .item:last-child { border-bottom: 0; }
  .item-title { font-size: 14px; font-weight: 600; color: #13221C; }
  .item-sub { font-size: 12px; color: #6B7B72; margin-top: 2px; }
  .item-amt { font-size: 14px; font-weight: 700; color: #1A4D38; white-space: nowrap; }
</style>
</head>
<body>
<div class="wrap">
  <div class="sum-card">
    <div class="sum-lbl">TỔNG CHI THÁNG NÀY</div>
    <div id="tong" class="sum-val">0 đ</div>
  </div>
  <div class="card">
    <h3>Ghi nhanh khoản chi (3 giây)</h3>
    <label>Nội dung chi</label>
    <input id="nd" type="text" placeholder="Ví dụ: Đi chợ sáng, mua sách cho con..." />
    <label>Số tiền (VNĐ)</label>
    <input id="st" type="number" inputmode="numeric" placeholder="Ví dụ: 185000" />
    <label>Danh mục</label>
    <select id="dm">
      <option>Ăn uống</option>
      <option>Con cái</option>
      <option>Gia đình</option>
      <option>Mua sắm</option>
      <option>Khác</option>
    </select>
    <button id="btn" onclick="luu()">Lưu vào Google Sheet</button>
    <div id="msg" class="msg"></div>
  </div>
  <div class="card">
    <h3>5 khoản chi gần nhất</h3>
    <div id="ds"><div class="item-sub">Đang tải dữ liệu...</div></div>
  </div>
</div>
<script>
  function fmt(n) { return Number(n || 0).toLocaleString("vi-VN") + " đ"; }
  function render(data) {
    document.getElementById("tong").textContent = fmt(data.tongThang);
    var box = document.getElementById("ds");
    if (!data.ganNhat || data.ganNhat.length === 0) {
      box.innerHTML = '<div class="item-sub">Chưa có khoản chi nào.</div>';
      return;
    }
    box.innerHTML = data.ganNhat.map(function(x) {
      return '<div class="item"><div><div class="item-title">' + x.noiDung +
        '</div><div class="item-sub">' + x.danhMuc + ' · ' + x.ngay +
        '</div></div><div class="item-amt">' + fmt(x.soTien) + '</div></div>';
    }).join("");
  }
  function luu() {
    var nd = document.getElementById("nd").value.trim();
    var st = document.getElementById("st").value.trim();
    var dm = document.getElementById("dm").value;
    if (!nd || !st) { document.getElementById("msg").textContent = "Bạn điền đủ nội dung và số tiền nhé!"; return; }
    var btn = document.getElementById("btn");
    btn.disabled = true; btn.textContent = "Đang lưu...";
    google.script.run.withSuccessHandler(function(data) {
      render(data);
      document.getElementById("nd").value = "";
      document.getElementById("st").value = "";
      document.getElementById("msg").textContent = "Đã lưu vào Google Sheet!";
      btn.disabled = false; btn.textContent = "Lưu vào Google Sheet";
    }).withFailureHandler(function(err) {
      document.getElementById("msg").textContent = "Lỗi: " + err.message;
      btn.disabled = false; btn.textContent = "Lưu vào Google Sheet";
    }).themChiTieu(nd, st, dm);
  }
  google.script.run.withSuccessHandler(render).layDuLieu();
</script>
</body>
</html>`;
}
