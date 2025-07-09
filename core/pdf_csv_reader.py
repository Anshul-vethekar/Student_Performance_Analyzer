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
    import openpyxl
    wb = openpyxl.load_workbook(xlsx_path)
    sheet = wb.active

    subjects = []
    wrapped = None
    stop_after_uiux = False

    for idx, row in enumerate(sheet.iter_rows(values_only=True), start=1):
        if not any(row):
            continue

        col0 = str(row[0]).strip() if row[0] else ""
        row_text = " ".join([str(c).lower() for c in row if isinstance(c, str)])

        print(f"\n[ROW {idx}] RAW: {row}")

        if "title" in col0.lower() or "subject" in col0.lower():
            print(f"[SKIP] Skipping header row: {col0}")
            continue
        if "date" in row_text or "marksheet" in row_text or "result declared" in row_text:
            print(f"[SKIP] Skipping meta row: {row_text}")
            continue

        # STOP parsing if UI/UX DESIGN has already been processed
        if stop_after_uiux:
            print(f"[STOP] Skipping after UI/UX DESIGN row.")
            break

        has_nums = any(str(c).isdigit() for c in row[1:])
        if col0 and not has_nums:
            wrapped = f"{(wrapped or '')} {col0}".strip()
            print(f"[WRAP] Appending wrapped subject: {wrapped}")
            continue

        if has_nums:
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

                print(f"[PARSE] {name} | TH: {theory_obt}/{theory_max}, PR: {practical_obt}/{practical_max}, SLA: {sla_obt}/{sla_max}, CR: {credit}")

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

                # Stop parsing right after UI/UX DESIGN
                if "ux design" in name.lower():
                    print(f"[TRIGGER] UI/UX DESIGN found, ending parsing after this.")
                    stop_after_uiux = True

            except Exception as e:
                print(f"[WARNING] Failed to parse row: {row} | Error: {e}")

    if not subjects:
        raise ValueError("No subjects parsed – check XLSX format.")

    # Extract overall percentage (optional fallback)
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
