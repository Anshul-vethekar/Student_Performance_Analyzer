# core/pdf_csv_reader.py
import requests, base64, json, os, re, openpyxl

API_KEY = "KMgk3F33HHEGVwKS1kb7yCX0yGpc6QHD"  # Replace with your ConvertAPI key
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
    wb = openpyxl.load_workbook(xlsx_path)
    sheet = wb.active

    subjects = []
    wrapped = None

    for row in sheet.iter_rows(values_only=True):
        if not any(row):
            continue

        col0 = str(row[0]).strip() if row[0] else ""

        if "TITLE" in col0.upper() or "SUBJECT" in col0.upper():
            continue

        has_nums = any(str(c).isdigit() for c in row[1:])
        if col0 and not has_nums:
            wrapped = f"{(wrapped or '')} {col0}".strip()
            continue

        if has_nums:
            if has_nums:
            # Skip rows that contain DATE or known non-subject phrases
                if "date" in col0.lower() or "marksheet" in col0.lower() or "this marksheet" in col0.lower():
                    continue

            name = wrapped or col0
            wrapped = None

            try:
                th_max = _i(row[4])
                th_obt = _i(row[5])
                sa_th_max = _i(row[6])
                sa_th_obt = _i(row[7])
                theory_max = th_max + sa_th_max
                theory_obt = th_obt + sa_th_obt

                pr1_max = _i(row[12])
                pr1_obt = _i(row[13])
                pr2_max = _i(row[14])
                pr2_obt = _i(row[16])
                practical_max = pr1_max + pr2_max
                practical_obt = pr1_obt + pr2_obt

                sla_max = _i(row[17])
                sla_obt = _i(row[19])

                credit = _i(row[20])
                total = theory_obt + practical_obt + sla_obt
                max_total = theory_max + practical_max + sla_max

                subjects.append({
                    "subject"       : _clean(name),
                    "theory"        : theory_obt,  "theory_max": theory_max,
                    "practical"     : practical_obt, "practical_max": practical_max,
                    "sla"           : sla_obt,     "sla_max": sla_max,
                    "credits"       : credit,
                    "total"         : total,
                    "max_total"     : max_total,
                    "grade"         : "-",
                    "gpa_weight"    : 0.0
                })

                # Debug subject
                print("[DEBUG] Parsed Subject:", name, "| Total:", total, "/", max_total)

            except Exception as e:
                print("[WARNING] Failed to parse subject row:", row, "| Error:", e)

    if not subjects:
        raise ValueError("No subjects parsed – check XLSX format.")

    # Extract overall percentage
    pct_vals = [
        float(c) for r in sheet.iter_rows(values_only=True)
        for c in r if isinstance(c, (int, float)) and 40 <= c <= 100
    ]
    overall_pct = max(pct_vals) if pct_vals else 0.0

    return subjects, "Semester", overall_pct


def _i(val):
    try:
        return int(str(val).replace(",", "").strip())
    except (TypeError, ValueError):
        return 0

def _clean(txt: str) -> str:
    txt = txt.replace("\n", " ").replace("  ", " ").strip().title()
    txt = re.sub(r"(?<=[a-z])(?=[A-Z])", " ", txt)
    return " ".join(txt.split())
