import requests, base64, json, os, re, openpyxl

API_KEY = "rTufbCwLnvjsiTZQmwH4FeQvARvEBFnp"  # Your ConvertAPI key
CONVERT_URL = "https://v2.convertapi.com/convert/pdf/to/xlsx"
OUT_XLSX = "converted_result.xlsx"

def convert_pdf_to_xlsx(pdf_path: str) -> str:
    with open(pdf_path, "rb") as f:
        encoded = base64.b64encode(f.read()).decode()

    payload = {
        "Parameters": [
            {"Name": "File", "FileValue": {"Name": os.path.basename(pdf_path), "Data": encoded}},
            {"Name": "StoreFile", "Value": True}
        ]
    }
    headers = {"Authorization": f"Bearer {API_KEY}", "Content-Type": "application/json"}
    resp = requests.post(CONVERT_URL, headers=headers, data=json.dumps(payload))
    resp.raise_for_status()

    xlsx_url = resp.json()["Files"][0]["Url"]
    with open(OUT_XLSX, "wb") as out:
        out.write(requests.get(xlsx_url).content)
    return OUT_XLSX


# ------------- XLSX Parsing -------------------
def parse_xlsx_to_subjects(xlsx_path: str):
    """
    Works with the 14‑column ConvertAPI sheet:
        0  Subject
        1  FA‑TH MAX   2  FA‑TH OBT
        3  SA‑TH MAX   4  SA‑TH OBT
        5  TOTAL MAX   6  TOTAL OBT
        7  FA‑PR MAX   8  FA‑PR OBT
        9  SA‑PR MAX  10  SA‑PR OBT
       11  SO  MAX   12  SO  OBT
       13  Credits
    """
    wb    = openpyxl.load_workbook(xlsx_path, data_only=True)
    sheet = wb.active

    subjects, wrapped = [], None
    stop_after_uiux   = False

    for idx, row in enumerate(sheet.iter_rows(values_only=True), start=1):
        if not any(row):
            continue

        first = str(row[0]).strip() if row[0] else ""

        # Skip header/meta rows
        if any(k in first.lower() for k in ("title", "subject", "theory")):
            continue
        if "marksheet" in first.lower() or "date" in first.lower():
            continue

        if stop_after_uiux:
            break

        nums_present = any(isinstance(c, (int, float)) for c in row[1:])
        if first and not nums_present:
            wrapped = f"{(wrapped or '')} {first}".strip()
            continue

        if nums_present:
            name, wrapped = (wrapped or "") + " " + first if wrapped else first, None

            g = lambda v: int(float(v)) if isinstance(v, (int, float)) else 0

            try:
                theory_max    = g(row[1]) + g(row[3])
                theory_obt    = g(row[2]) + g(row[4])
                practical_max = g(row[7]) + g(row[9])
                practical_obt = g(row[8]) + g(row[10])
                sla_max       = g(row[11])
                sla_obt       = g(row[12])
                credit        = g(row[13])
                total_obt     = g(row[6])
                total_max     = g(row[5])

                subjects.append({
                    "subject"       : _clean(name.strip()),
                    "theory"        : theory_obt,   "theory_max"   : theory_max,
                    "practical"     : practical_obt,"practical_max": practical_max,
                    "sla"           : sla_obt,      "sla_max"      : sla_max,
                    "credits"       : credit,
                    "total"         : total_obt,    "max_total"    : total_max,
                    "grade"         : "-",          "gpa_weight"   : 0.0,
                })

                if "ux design" in name.lower():
                    stop_after_uiux = True

            except Exception as exc:
                print(f"[WARN] Row {idx} parse fail: {exc}")

    if not subjects:
        raise ValueError("No subjects parsed – check XLSX layout again.")

    return subjects, "Semester", 0.0  # overall % not used elsewhere

def _i(val):
    try:
        return int(str(val).replace(",", "").strip())
    except (TypeError, ValueError):
        return 0

def _clean(txt: str) -> str:
    txt = txt.replace("\n", " ").replace("  ", " ").strip().title()
    txt = re.sub(r"(?<=[a-z])(?=[A-Z])", " ", txt)
    return " ".join(txt.split())
