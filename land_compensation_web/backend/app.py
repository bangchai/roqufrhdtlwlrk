# app.py
from flask import Flask, request, jsonify, send_file, send_from_directory
from utils import lookup_land_price_by_jibun, calc_compensation
from excel_export import make_excel_bytes
import csv, io, os

app = Flask(__name__, static_folder="../frontend", template_folder="../frontend")

@app.route("/")
def index():
    return send_from_directory(app.template_folder, "index.html")

@app.route("/api/calc", methods=["POST"])
def api_calc():
    data = request.json
    sido = data.get("sido")
    sigungu = data.get("sigungu")
    eup = data.get("eupmyeon")
    jibun = data.get("jibun")
    area = float(data.get("area", 0))
    res = lookup_land_price_by_jibun(sido, sigungu, eup, jibun)
    if not res:
        return jsonify({"error":"조회 실패"}), 500
    unit = res["unit_price"]
    total = calc_compensation(unit, area)
    return jsonify({
        "unit_price": unit,
        "base_date": res.get("base_date"),
        "pnu": res.get("pnu"),
        "compensation": total,
        "note": res.get("note")
    })

@app.route("/api/batch_upload", methods=["POST"])
def api_batch_upload():
    if 'file' not in request.files:
        return jsonify({"error":"file required"}), 400
    f = request.files['file']
    stream = io.StringIO(f.stream.read().decode("utf-8"))
    reader = csv.DictReader(stream)
    rows=[]
    for row in reader:
        sido=row.get("시도"); sig=row.get("시군구"); eup=row.get("읍면동")
        jib=row.get("지번"); area=float(row.get("편입면적") or 0)
        rec={"시도":sido,"시군구":sig,"읍면동":eup,"지번":jib,
             "편입면적":area,"PNU":None,"단가(원/㎡)":None,"기준일":None,
             "보상금(원)":None,"오류":None,"메모":None}
        try:
            res=lookup_land_price_by_jibun(sido,sig,eup,jib)
            if not res:
                rec["오류"]="조회실패"
            else:
                rec["PNU"]=res.get("pnu")
                rec["단가(원/㎡)"]=res.get("unit_price")
                rec["기준일"]=res.get("base_date")
                rec["보상금(원)"]=calc_compensation(res["unit_price"],area)
                rec["메모"]=res.get("note")
        except Exception as e:
            rec["오류"]=str(e)
        rows.append(rec)

    excel_bytes = make_excel_bytes(rows)
    return send_file(io.BytesIO(excel_bytes),
        mimetype="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        as_attachment=True,
        download_name="compensation_result.xlsx")

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
