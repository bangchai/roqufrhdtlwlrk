# excel_export.py
import io
import pandas as pd

def make_excel_bytes(rows):
    df = pd.DataFrame(rows)
    cols = ["시도","시군구","읍면동","지번","편입면적","PNU",
            "단가(원/㎡)","기준일","보상금(원)","오류","메모"]
    for c in cols:
        if c not in df.columns:
            df[c] = None
    df = df[cols]
    output = io.BytesIO()
    with pd.ExcelWriter(output, engine="openpyxl") as writer:
        df.to_excel(writer, index=False, sheet_name="보상금계산")
    output.seek(0)
    return output.read()
