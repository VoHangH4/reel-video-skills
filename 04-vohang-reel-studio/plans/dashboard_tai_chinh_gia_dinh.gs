/**
 * Tập 4 — Dashboard Tài Chính Gia Đình Tự Động Cập Nhật (Võ Hằng · Mẹ Xanh Lá)
 * Đã kiểm thử thực tế 100% trên Google Sheets tiếng Việt (tự nhận diện dấu ; hay , theo locale).
 * Chạy 1 lần hàm taoDashboardTaiChinh():
 * - Tầng 1: 4 Thẻ chỉ số cốt lõi (Tổng Thu | Tổng Chi | Tích Lũy % | Đối Chiếu Khớp Sổ)
 * - Tầng 2: 2 Biểu đồ toàn cảnh (Dòng tiền đi về đâu + Đà tích lũy vs Mục tiêu)
 * - Tầng 3: Phân bổ Tài sản & Đầu tư + Dự kiến tích lũy 3 năm
 */
function taoDashboardTaiChinh() {
  const ss = SpreadsheetApp.getActiveSpreadsheet();
  const loc = String(ss.getSpreadsheetLocale() || "").toLowerCase();
  const sep = (loc.indexOf("vi") === 0 || loc.indexOf("fr") === 0 || loc.indexOf("de") === 0) ? ";" : ",";

  function fSumIfs(pairs) {
    return "=SUMIFS(" + pairs.join(sep) + ")";
  }

  // 1. Chuẩn bị sheet dữ liệu mẫu NKC_Demo (định dạng cột Tháng là văn bản "@" để không bị đổi sang ngày)
  let nkc = ss.getSheetByName("NKC_Demo");
  if (!nkc) {
    nkc = ss.insertSheet("NKC_Demo");
  } else {
    nkc.clear();
  }
  nkc.appendRow(["Ngày", "Tháng", "Loại GD", "Danh mục", "Nội dung", "Số tiền", "Tài khoản"]);
  const mau = [
    ["05/07/2026", "07/2026", "THU", "Lương & Thu nhập", "Lương tháng 7", 32000000, "Ngân hàng"],
    ["12/07/2026", "07/2026", "CHI", "Chi tiêu thiết yếu", "Ăn uống & sinh hoạt", 14500000, "Ngân hàng"],
    ["15/07/2026", "07/2026", "TRÍCH QUỸ", "Tích lũy / Quỹ", "Quỹ dự phòng gia đình", 8500000, "Tiết kiệm"],
    ["20/07/2026", "07/2026", "ĐẦU TƯ", "Đầu tư / Tài sản", "Mua vàng tích sản", 9000000, "Vàng"],

    ["05/08/2026", "08/2026", "THU", "Lương & Thu nhập", "Lương tháng 8", 34000000, "Ngân hàng"],
    ["14/08/2026", "08/2026", "CHI", "Chi tiêu thiết yếu", "Sinh hoạt & học phí con", 15800000, "Ngân hàng"],
    ["18/08/2026", "08/2026", "TRÍCH QUỸ", "Tích lũy / Quỹ", "Quỹ dự phòng gia đình", 9200000, "Tiết kiệm"],
    ["22/08/2026", "08/2026", "ĐẦU TƯ", "Đầu tư / Tài sản", "Quỹ mở ETF", 9000000, "Cổ phiếu / Quỹ mở"],

    ["05/09/2026", "09/2026", "THU", "Lương & Thu nhập", "Lương tháng 9", 33500000, "Ngân hàng"],
    ["15/09/2026", "09/2026", "CHI", "Chi tiêu thiết yếu", "Ăn uống & điện nước", 14200000, "Ngân hàng"],
    ["19/09/2026", "09/2026", "TRÍCH QUỸ", "Tích lũy / Quỹ", "Quỹ dự phòng gia đình", 9300000, "Tiết kiệm"],
    ["25/09/2026", "09/2026", "ĐẦU TƯ", "Đầu tư / Tài sản", "Mua vàng tích sản", 10000000, "Vàng"],

    ["05/10/2026", "10/2026", "THU", "Lương & Thu nhập", "Lương tháng 10", 35000000, "Ngân hàng"],
    ["13/10/2026", "10/2026", "CHI", "Chi tiêu thiết yếu", "Sinh hoạt gia đình", 15000000, "Ngân hàng"],
    ["18/10/2026", "10/2026", "TRÍCH QUỸ", "Tích lũy / Quỹ", "Quỹ dự phòng gia đình", 9500000, "Tiết kiệm"],
    ["24/10/2026", "10/2026", "ĐẦU TƯ", "Đầu tư / Tài sản", "Quỹ mở ETF", 10500000, "Cổ phiếu / Quỹ mở"],

    ["05/11/2026", "11/2026", "THU", "Lương & Thu nhập", "Lương tháng 11", 36000000, "Ngân hàng"],
    ["14/11/2026", "11/2026", "CHI", "Chi tiêu thiết yếu", "Chi tiêu gia đình", 14800000, "Ngân hàng"],
    ["18/11/2026", "11/2026", "TRÍCH QUỸ", "Tích lũy / Quỹ", "Quỹ dự phòng gia đình", 10200000, "Tiết kiệm"],
    ["22/11/2026", "11/2026", "ĐẦU TƯ", "Đầu tư / Tài sản", "Mua vàng tích sản", 11000000, "Vàng"],

    ["05/12/2026", "12/2026", "THU", "Lương & Thu nhập", "Lương & thưởng tháng 12", 42000000, "Ngân hàng"],
    ["10/12/2026", "12/2026", "CHI", "Chi tiêu thiết yếu", "Đi chợ, điện nước, học con", 16200000, "Ngân hàng"],
    ["11/12/2026", "12/2026", "TRÍCH QUỸ", "Tích lũy / Quỹ", "Quỹ dự phòng & Tết", 11800000, "Tiết kiệm"],
    ["11/12/2026", "12/2026", "ĐẦU TƯ", "Đầu tư / Tài sản", "Tích sản dài hạn", 14000000, "Vàng"]
  ];
  nkc.getRange(2, 1, mau.length, 2).setNumberFormat("@");
  nkc.getRange(2, 1, mau.length, 7).setValues(mau);
  nkc.getRange("A1:G1").setBackground("#1A4D38").setFontColor("#FFFDF7").setFontWeight("bold");
  nkc.getRange("F2:F500").setNumberFormat("#,##0");

  // Gắn Dropdown (Xác thực dữ liệu) cho 3 cột Loại GD (C), Danh mục (D), Tài khoản (G) và bật Bộ lọc dòng 1
  const ruleLoai = SpreadsheetApp.newDataValidation()
    .requireValueInList(["CHI", "THU", "TRÍCH QUỸ", "ĐẦU TƯ"], true)
    .setAllowInvalid(false).build();
  const ruleDM = SpreadsheetApp.newDataValidation()
    .requireValueInList(["Chi tiêu thiết yếu", "Lương & Thu nhập", "Tích lũy / Quỹ", "Đầu tư / Tài sản"], true)
    .setAllowInvalid(true).build();
  const ruleTK = SpreadsheetApp.newDataValidation()
    .requireValueInList(["Ngân hàng", "Tiết kiệm", "Vàng", "Cổ phiếu / Quỹ mở"], true)
    .setAllowInvalid(true).build();
  nkc.getRange("C2:C500").setDataValidation(ruleLoai);
  nkc.getRange("D2:D500").setDataValidation(ruleDM);
  nkc.getRange("G2:G500").setDataValidation(ruleTK);
  if (nkc.getFilter()) { nkc.getFilter().remove(); }
  nkc.getRange("A1:G500").createFilter();

  // 2. Tạo mới hoặc làm sạch sheet Dashboard
  let db = ss.getSheetByName("Dashboard");
  if (!db) {
    db = ss.insertSheet("Dashboard", 0);
  } else {
    db.clear();
    db.getCharts().forEach(function (c) { db.removeChart(c); });
  }
  db.setHiddenGridlines(true);

  // Độ rộng cột cân đối (A=lề, B-C=Khối 1, D=khe, E-F-G=Khối 2, H=khe, I-J=Khối 3)
  const widths = [24, 210, 165, 22, 125, 165, 165, 22, 220, 165];
  widths.forEach(function (w, i) { db.setColumnWidth(i + 1, w); });

  // Tiêu đề chính
  db.getRange("B2:J2").merge()
    .setValue("DASHBOARD TÀI CHÍNH GIA ĐÌNH · TOÀN CẢNH DÒNG TIỀN & TÍCH LŨY 1–3–5 NĂM")
    .setBackground("#1A4D38").setFontColor("#FFFDF7")
    .setFontSize(14).setFontWeight("bold").setVerticalAlignment("middle");
  db.setRowHeight(2, 42);

  // Ô chọn tháng & mục tiêu (định dạng C3 là "@" để giữ nguyên text "12/2026")
  const thangXem = "12/2026";
  db.getRange("B3").setValue("Tháng đang xem:").setFontWeight("bold").setFontColor("#1A4D38");
  db.getRange("C3").setNumberFormat("@").setValue(thangXem).setBackground("#FDF4E2").setFontWeight("bold").setHorizontalAlignment("center");
  db.getRange("E3:F3").merge().setValue("Mục tiêu tích lũy / tháng:").setFontWeight("bold").setFontColor("#1A4D38").setHorizontalAlignment("right");
  db.getRange("G3").setValue(20000000).setNumberFormat('#,##0 "đ"').setBackground("#FDF4E2").setFontWeight("bold").setHorizontalAlignment("center");

  // ================= TẦNG 1: 4 THẺ CHỈ SỐ CỐT LÕI =================
  const fThu = fSumIfs(["NKC_Demo!F:F", "NKC_Demo!B:B", "C3", "NKC_Demo!C:C", '"THU"']);
  const fChi = fSumIfs(["NKC_Demo!F:F", "NKC_Demo!B:B", "C3", "NKC_Demo!C:C", '"CHI"']);
  const fQuy = 'SUMIFS(NKC_Demo!F:F' + sep + 'NKC_Demo!B:B' + sep + 'C3' + sep + 'NKC_Demo!C:C' + sep + '"TRÍCH QUỸ")';
  const fDT  = 'SUMIFS(NKC_Demo!F:F' + sep + 'NKC_Demo!B:B' + sep + 'C3' + sep + 'NKC_Demo!C:C' + sep + '"ĐẦU TƯ")';

  const cards = [
    { top: "B5:C5", val: "B6:C6", box: "B5:C6", lbl: "TỔNG THU THÁNG", formula: fThu, bg: "#EBF3EE", fg: "#1A4D38", fmt: '#,##0 "đ"' },
    { top: "E5:F5", val: "E6:F6", box: "E5:F6", lbl: "TỔNG CHI THỰC", formula: fChi, bg: "#FDECEA", fg: "#B9382E", fmt: '#,##0 "đ"' },
    { top: "G5:G5", val: "G6:G6", box: "G5:G6", lbl: "TÍCH LŨY (% THU)", formula: "=IFERROR((" + fQuy + "+" + fDT + ")/B6" + sep + "0)", bg: "#FDF4E2", fg: "#B86F0E", fmt: "0.0%" },
    { top: "I5:J5", val: "I6:J6", box: "I5:J6", lbl: "CHÊNH LỆCH ĐỐI CHIẾU SỔ", formula: "=B6-E6-" + fQuy + "-" + fDT, bg: "#EBF3EE", fg: "#1A4D38", fmt: '#,##0 "đ"' }
  ];

  db.setRowHeight(5, 26);
  db.setRowHeight(6, 42);
  cards.forEach(function (c) {
    db.getRange(c.top).merge()
      .setValue(c.lbl).setBackground(c.bg).setFontColor("#4A5D52")
      .setFontSize(10).setFontWeight("bold").setHorizontalAlignment("center").setVerticalAlignment("bottom");
    db.getRange(c.val).merge()
      .setFormula(c.formula).setNumberFormat(c.fmt).setBackground(c.bg).setFontColor(c.fg)
      .setFontSize(17).setFontWeight("bold").setHorizontalAlignment("center").setVerticalAlignment("middle");
    db.getRange(c.box).setBorder(true, true, true, true, false, false, "#D8D2C2", SpreadsheetApp.BorderStyle.SOLID);
  });

  // ================= TẦNG 2: BẢNG DỮ LIỆU CHO 2 BIỂU ĐỒ TOÀN CẢNH =================
  db.getRange("B8:C8").merge().setValue("DÒNG TIỀN THÁNG NÀY ĐI VỀ ĐÂU").setBackground("#1A4D38").setFontColor("#FFFDF7").setFontWeight("bold");
  db.getRange("B9:C12").setValues([
    ["Chi tiêu thiết yếu", fChi],
    ["Tích lũy / Quỹ dự phòng", "=" + fQuy],
    ["Đầu tư dài hạn", "=" + fDT],
    ["Chưa phân bổ", "=I6"]
  ]);
  db.getRange("C9:C12").setNumberFormat("#,##0");

  db.getRange("E8:G8").merge().setValue("ĐÀ TÍCH LŨY 6 THÁNG VS MỤC TIÊU").setBackground("#1A4D38").setFontColor("#FFFDF7").setFontWeight("bold");
  db.getRange("E9:G9").setValues([["Tháng", "Tích lũy thực tế", "Mục tiêu tháng"]]).setFontWeight("bold").setBackground("#EBF3EE");
  const months = ["07/2026", "08/2026", "09/2026", "10/2026", "11/2026", "12/2026"];
  db.getRange("E10:E15").setNumberFormat("@");
  months.forEach(function (m, idx) {
    const r = 10 + idx;
    db.getRange(r, 5).setValue(m);
    const fmQuy = 'SUMIFS(NKC_Demo!F:F' + sep + 'NKC_Demo!B:B' + sep + 'E' + r + sep + 'NKC_Demo!C:C' + sep + '"TRÍCH QUỸ")';
    const fmDT  = 'SUMIFS(NKC_Demo!F:F' + sep + 'NKC_Demo!B:B' + sep + 'E' + r + sep + 'NKC_Demo!C:C' + sep + '"ĐẦU TƯ")';
    db.getRange(r, 6).setFormula("=" + fmQuy + "+" + fmDT);
    db.getRange(r, 7).setFormula("=$G$3");
  });
  db.getRange("F10:G15").setNumberFormat("#,##0");

  // ================= TẦNG 3: BẢN ĐỒ PHÂN BỔ ĐẦU TƯ & TÀI SẢN =================
  db.getRange("I8:J8").merge().setValue("PHÂN BỔ TÀI SẢN & ĐẦU TƯ").setBackground("#1A4D38").setFontColor("#FFFDF7").setFontWeight("bold");
  db.getRange("I9:J12").setValues([
    ["Quỹ Tiết kiệm / Dự phòng", fSumIfs(["NKC_Demo!F:F", "NKC_Demo!G:G", '"Tiết kiệm"'])],
    ["Vàng tích sản", fSumIfs(["NKC_Demo!F:F", "NKC_Demo!G:G", '"Vàng"'])],
    ["Cổ phiếu / Quỹ mở", fSumIfs(["NKC_Demo!F:F", "NKC_Demo!G:G", '"Cổ phiếu / Quỹ mở"'])],
    ["Dự kiến tích lũy 3 năm", "=AVERAGE(F10:F15)*36"]
  ]);
  db.getRange("J9:J12").setNumberFormat('#,##0 "đ"');
  db.getRange("I12:J12").setBackground("#FDF4E2").setFontWeight("bold").setFontColor("#B86F0E");

  SpreadsheetApp.flush();

  // ================= DỰNG 2 BIỂU ĐỒ TRỰC QUAN TỰ ĐỘNG =================
  const chartFlow = db.newChart()
    .setChartType(Charts.ChartType.PIE)
    .addRange(db.getRange("B9:C11"))
    .setOption("title", "Dòng tiền tháng " + thangXem + " đi về đâu?")
    .setOption("pieHole", 0.48)
    .setOption("colors", ["#D6453A", "#1A4D38", "#D98A1A"])
    .setOption("legend", { position: "bottom" })
    .setPosition(17, 2, 0, 0)
    .setOption("width", 460)
    .setOption("height", 300)
    .build();
  db.insertChart(chartFlow);

  const chartGrowth = db.newChart()
    .setChartType(Charts.ChartType.COMBO)
    .addRange(db.getRange("E9:G15"))
    .setOption("title", "Đà Tích Lũy Hàng Tháng so với Mục Tiêu")
    .setOption("seriesType", "bars")
    .setOption("series", { 0: { color: "#1A4D38" }, 1: { type: "line", color: "#D98A1A", lineWidth: 3 } })
    .setOption("legend", { position: "bottom" })
    .setPosition(17, 5, 10, 0)
    .setOption("width", 580)
    .setOption("height", 300)
    .build();
  db.insertChart(chartGrowth);
}
