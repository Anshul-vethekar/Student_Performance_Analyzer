GRADE_SCALE = [
    (90, "O", 10),
    (80, "A+", 9),
    (70, "A", 8),
    (60, "B+", 7),
    (50, "B", 6),
    (40, "C", 5),
]

def _grade_from_pct(p):
    for limit, g, w in GRADE_SCALE:
        if p >= limit:
            return g, w
    return "F", 0

def calculate_gpa_and_grades(subjects):
    total_credits = weighted = 0

    for s in subjects:
        obt = maxi = 0
        for part in ("theory", "practical", "sla"):
            max_key = f"{part}_max"
            if s.get(max_key, 0) > 0:
                obt += s.get(part, 0)
                maxi += s[max_key]

        if maxi == 0:
            continue

        pct = (obt / maxi) * 100
        grade, gpa = _grade_from_pct(pct)

        s.update({
            "total": obt,
            "max_total": maxi,
            "grade": grade,
            "gpa_weight": gpa,
            "percentage": pct
        })

        total_credits += s["credits"]
        weighted += gpa * s["credits"]

    overall_gpa = round(weighted / total_credits, 2) if total_credits else 0.0
    return subjects, overall_gpa
