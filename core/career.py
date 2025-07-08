# core/career.py
"""
Career Recommender
──────────────────
• Uses strong subjects (grade ≥ A) to suggest up‑to‑three career paths.
• Calculates a simple percentage fit score.
• Maps each suggestion to key skills + paid courses.
"""

# ---------- subject → skills -------------------------------------------------
SUBJECT_SKILLS = {
    "Java Programming": ["OOPs", "Spring Boot", "REST APIs"],
    "Data Communication And Computer Network": ["TCP/IP", "Routing", "Network Security"],
    "Microprocessor Programming": ["Embedded C", "Assembly", "IoT"],
    "Mathematics For Machine Learning": ["Linear Algebra", "Statistics", "Python"],
    "Ui/Ux Design": ["Figma", "Wireframing", "User Research"],
    "Environmental Education And Sustainability": ["ESG Reporting", "Green Audits"]
}

# ---------- career database --------------------------------------------------
CAREER_DB = [
    {
        "name": "Backend Software Developer",
        "keywords": ["Java Programming", "Data Communication"],
        "resources": [
            ("Coursera – Java Programming & Software Eng.", "https://www.coursera.org/specializations/java-programming"),
            ("Udemy – Java Masterclass", "https://www.udemy.com/course/java-the-complete-java-developer-course/"),
            ("Pluralsight – Clean Code", "https://www.pluralsight.com/courses/clean-code")
        ]
    },
    {
        "name": "Embedded / IoT Engineer",
        "keywords": ["Microprocessor Programming"],
        "resources": [
            ("Coursera – Introduction to IoT", "https://www.coursera.org/learn/iot"),
            ("Udemy – ARM Microcontroller", "https://www.udemy.com/course/arm-cortex-m-programming/"),
            ("Skill‑Lync – Embedded Systems", "https://skill-lync.com/electrical-engineering-courses/embedded-systems")
        ]
    },
    {
        "name": "AI / ML Engineer",
        "keywords": ["Mathematics For Machine Learning"],
        "resources": [
            ("Coursera – Machine Learning (Andrew Ng)", "https://www.coursera.org/learn/machine-learning"),
            ("Udemy – AI & ML A‑Z", "https://www.udemy.com/course/artificial-intelligence-az/"),
            ("Simplilearn – AI & ML Certificate", "https://www.simplilearn.com/ai-and-machine-learning")
        ]
    },
    {
        "name": "UI / UX Designer",
        "keywords": ["Ui/Ux Design"],
        "resources": [
            ("Coursera – Google UX Design Cert.", "https://www.coursera.org/professional-certificates/google-ux-design"),
            ("Interaction‑Design Foundation", "https://www.interaction-design.org/"),
            ("Udemy – Figma Masterclass", "https://www.udemy.com/course/the-ultimate-figma-course/")
        ]
    },
    {
        "name": "Sustainability Analyst",
        "keywords": ["Environmental Education And Sustainability"],
        "resources": [
            ("edX – Corporate Sustainability", "https://www.edx.org/professional-certificate/harvardx-corporate-sustainability-and-innovation"),
            ("Coursera – Environmental Management", "https://www.coursera.org/specializations/environmental-management"),
            ("Udemy – Environmental Impact Assessment", "https://www.udemy.com/course/environmental-impact-assessment/")
        ]
    }
]

# ---------- helpers ----------------------------------------------------------
def _skills_for(subject):
    return SUBJECT_SKILLS.get(subject, [])

def _fit_score(match_cnt, total_kw):
    return int((match_cnt / total_kw) * 100)

def recommend_careers(subject_rows, top_n=3):
    """
    subject_rows : list[dict] from analyzer (keys: subject, grade, gpa_weight)
    returns      : list[dict] each with:
      name, fit, top_subject, skills, courses
    """
    strong = [r for r in subject_rows if r["grade"] in ("O", "A+", "A")]
    matches = []
    for career in CAREER_DB:
        matched = [r for r in strong if any(k.lower() in r["subject"].lower()
                                            for k in career["keywords"])]
        if matched:
            best = max(matched, key=lambda r: r["gpa_weight"])
            fit = _fit_score(len(matched), len(career["keywords"]))
            matches.append({
                "name": career["name"],
                "fit": fit,
                "top_subject": best["subject"],
                "skills": _skills_for(best["subject"]),
                "courses": career["resources"]
            })
    matches.sort(key=lambda d: (-d["fit"], d["name"]))
    return matches[:top_n]
