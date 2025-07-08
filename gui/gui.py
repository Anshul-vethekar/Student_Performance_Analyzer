# gui/gui.py
import tkinter as tk
import os, re, tempfile, shutil, random, json
from tkinter import ttk, messagebox, filedialog
from PIL import Image, ImageTk, ImageDraw, ImageFilter
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

from db.db import (register_user, check_login, save_result, fetch_results, create_tables)
from core.pdf_csv_reader import convert_pdf_to_xlsx, parse_xlsx_to_subjects
from core.analyzer import calculate_gpa_and_grades
from core.planner import (generate_weekly_plan, load_saved_plan, notify_pending_tasks)
from core.career import recommend_careers, SUBJECT_SKILLS
from core.score_booster import simulate_gpa_with_boost
from utils.chart_generator import make_composite
from utils.helpers import open_file
from utils.security import send_otp, math_captcha
from config.constants import APP_TITLE, BACKGROUND_COLOR, PRIMARY_COLOR, FONT_FAMILY, grade_from_gpa, OPENAI_API_KEY

import openai; openai.api_key = OPENAI_API_KEY
IMG_DIR = "assets/images"; os.makedirs(IMG_DIR, exist_ok=True)

_slug = lambda t: re.sub(r'[^a-z0-9]', '', t.lower())
_clear = lambda w: [c.destroy() for c in w.winfo_children()]

# Color Palette
PRIMARY_COLOR = "#3E8EDE"
ACCENT_COLOR = "#D0E7FF"
BACKGROUND_COLOR = "#ffffff"
TEXT_COLOR = "#333333"
BUTTON_HOVER = "#2C6BC8"
FONT_FAMILY = "Segoe UI"

def wrap_label(text, width=15):
    return '\n'.join(text[i:i + width] for i in range(0, len(text), width))

# ───────────────── Last‑file persistence ────────────────
import json, pathlib, sys

_LAST_FILE = pathlib.Path("last_result.json")

def _remember_last_file(xlsx_path: str):
    """Dump path to disk so the app can reopen it next run."""
    try:
        _LAST_FILE.write_text(json.dumps({"xlsx": xlsx_path}))
    except Exception as e:
        print("⚠ could not remember last file:", e, file=sys.stderr)

def _get_last_file() -> str | None:
    try:
        if _LAST_FILE.exists():
            data = json.loads(_LAST_FILE.read_text())
            if os.path.exists(data.get("xlsx", "")):
                return data["xlsx"]
    except Exception:
        pass
    return None
# ─────────────────────────────────────────────────────────




def is_valid_password(password):
    if len(password) < 8: return False
    if not re.search(r"[A-Za-z]", password): return False
    if not re.search(r"[0-9]", password): return False
    if not re.search(r"[^A-Za-z0-9]", password): return False
    return True

def show_login_screen(root):
    _clear(root)
    root.configure(bg=BACKGROUND_COLOR)
    root.title("Student Performance Analyzer - Login")

    frame = tk.Frame(root, bg=BACKGROUND_COLOR)
    frame.pack(side="left", fill="both", expand=True, padx=60, pady=30)

    right_frame = tk.Frame(root, bg="#EAF4FF", width=450)
    right_frame.pack(side="right", fill="both", expand=True)

    tk.Label(frame, text="Login", font=(FONT_FAMILY, 26, "bold"), fg=PRIMARY_COLOR, bg=BACKGROUND_COLOR).grid(row=0, column=0, columnspan=2, pady=15)

    # Username
    tk.Label(frame, text="Username:", font=(FONT_FAMILY, 14), bg=BACKGROUND_COLOR).grid(row=1, column=0, sticky="w", pady=8)
    ent_user = tk.Entry(frame, width=30, font=(FONT_FAMILY, 12))
    ent_user.grid(row=1, column=1, pady=8)

    # Password
    tk.Label(frame, text="Password:", font=(FONT_FAMILY, 14), bg=BACKGROUND_COLOR).grid(row=2, column=0, sticky="w", pady=8)
    ent_pass = tk.Entry(frame, width=30, font=(FONT_FAMILY, 12), show="*")
    ent_pass.grid(row=2, column=1, pady=8)

    def toggle_password():
        if show_pass_var.get(): ent_pass.config(show="")
        else: ent_pass.config(show="*")

    show_pass_var = tk.BooleanVar()
    tk.Checkbutton(frame, text="Show Password", variable=show_pass_var, bg=BACKGROUND_COLOR, command=toggle_password).grid(row=3, column=1, sticky="w")

    def _try_login():
        user = check_login(ent_user.get(), ent_pass.get())
        if user: show_dashboard(root, user)
        else: messagebox.showerror("Login Failed", "Incorrect username or password.")

    btn_login = tk.Button(frame, text="Login", width=20, command=_try_login, bg="white", font=(FONT_FAMILY, 12))
    btn_login.grid(row=4, column=1, pady=12)

    link = tk.Label(frame, text="Don't have an account? Register here.", fg="blue", cursor="hand2", bg=BACKGROUND_COLOR, font=(FONT_FAMILY, 11))
    link.grid(row=5, column=1, pady=5, sticky="w")
    link.bind("<Button-1>", lambda e: show_register_screen(root))

    tk.Label(right_frame, text="Welcome to Student Performance Analyzer", font=(FONT_FAMILY, 20, "bold"), fg=PRIMARY_COLOR, bg="#EAF4FF").pack(pady=40)
    info_lines = [
        "Track your grades smartly",
        "Explore AI-powered study planning",
        "Receive career recommendations",
        "Stay ahead in your academic journey!"
    ]
    for line in info_lines:
        tk.Label(right_frame, text=line, font=(FONT_FAMILY, 14), bg="#EAF4FF").pack(pady=5)
def show_register_screen(root):
    _clear(root)
    root.configure(bg=BACKGROUND_COLOR)
    root.title("Student Performance Analyzer - Register")

    frame = tk.Frame(root, bg=BACKGROUND_COLOR)
    frame.pack(side="left", fill="both", expand=True, padx=60, pady=30)

    right_frame = tk.Frame(root, bg="#EAF4FF", width=450)
    right_frame.pack(side="right", fill="both", expand=True)

    tk.Label(frame, text="Register", font=(FONT_FAMILY, 26, "bold"), fg=PRIMARY_COLOR, bg=BACKGROUND_COLOR).grid(row=0, column=0, columnspan=2, pady=15)

    fields = {}
    row = 1
    for label in ("Username", "Password", "Semester", "Email"):
        tk.Label(frame, text=label + ":", font=(FONT_FAMILY, 14), bg=BACKGROUND_COLOR).grid(row=row, column=0, sticky="w", pady=8)
        
        if label == "Password":
            ent = tk.Entry(frame, width=30, font=(FONT_FAMILY, 12), show="*")  # ✅ MASKED by default
        else:
            ent = tk.Entry(frame, width=30, font=(FONT_FAMILY, 12))

        ent.grid(row=row, column=1, pady=8)
        fields[label.lower()] = ent
        row += 1


    def toggle_password():
        if show_pass_var.get(): fields["password"].config(show="")
        else: fields["password"].config(show="*")

    show_pass_var = tk.BooleanVar()
    tk.Checkbutton(frame, text="Show Password", variable=show_pass_var, bg=BACKGROUND_COLOR, command=toggle_password).grid(row=row, column=1, sticky="w")
    row += 1

    c_q, c_ans = math_captcha()
    tk.Label(frame, text=f"Captcha: {c_q}", font=(FONT_FAMILY, 14, "bold"), bg=BACKGROUND_COLOR).grid(row=row, column=0, columnspan=2, pady=(15, 5))
    row += 1
    ent_captcha = tk.Entry(frame, width=20, font=(FONT_FAMILY, 12))
    ent_captcha.grid(row=row, column=0, columnspan=2, pady=5)
    row += 1

    tk.Label(frame, text="Enter OTP:", font=(FONT_FAMILY, 14), bg=BACKGROUND_COLOR).grid(row=row, column=0, sticky="w", pady=8)
    ent_otp = tk.Entry(frame, width=20, font=(FONT_FAMILY, 12))
    ent_otp.grid(row=row, column=1, pady=8)
    row += 1

    otp_sent, otp_code = [False], ["000000"]

    def send_otp_click():
        if ent_captcha.get().strip() != str(c_ans):
            return messagebox.showerror("Captcha", "Incorrect captcha.")
        email = fields["email"].get().strip()
        if not email:
            return messagebox.showwarning("Email", "Enter email.")
        otp = f"{random.randint(100000, 999999)}"
        if send_otp(email, otp):
            otp_sent[0] = True
            otp_code[0] = otp
            messagebox.showinfo("OTP", f"OTP sent to {email}")

    btn_otp = tk.Button(frame, text="Send OTP", width=20, command=send_otp_click, bg="white")
    btn_otp.grid(row=row, column=0, columnspan=2, pady=8)
    row += 1

    def do_register():
        if not otp_sent[0] or ent_otp.get().strip() != otp_code[0]:
            return messagebox.showerror("OTP", "Invalid OTP.")
        password = fields["password"].get()
        if not is_valid_password(password):
            return messagebox.showerror("Password", "Password must be at least 8 characters, contain letters, digits, and a special character.")
        ok, msg = register_user(fields["username"].get(), password, fields["semester"].get(), fields["email"].get())
        messagebox.showinfo("Status", msg)
        if ok:
            show_login_screen(root)

    btn_register = tk.Button(frame, text="Register", width=20, command=do_register, bg="white")
    btn_register.grid(row=row, column=0, columnspan=2, pady=8)
    row += 1

    link = tk.Label(frame, text="Already have an account? Login here.", fg="blue", cursor="hand2", bg=BACKGROUND_COLOR, font=(FONT_FAMILY, 11))
    link.grid(row=row, column=0, columnspan=2, pady=5)
    link.bind("<Button-1>", lambda e: show_login_screen(root))

    tk.Label(right_frame, text="Join Student Performance Analyzer", font=(FONT_FAMILY, 20, "bold"), fg=PRIMARY_COLOR, bg="#EAF4FF").pack(pady=40)
    info_lines = [
        "Register to track grades smartly",
        "Access AI-powered study planner",
        "Get career recommendations",
        "Receive personalized learning tips",
        "Stay motivated, stay ahead!"
    ]
    for line in info_lines:
        tk.Label(right_frame, text=line, font=(FONT_FAMILY, 14), bg="#EAF4FF").pack(pady=5)

def show_dashboard(root, user, is_new=False):

    _clear(root)
    root.configure(bg=BACKGROUND_COLOR)
    root.title(APP_TITLE)
    tmp_xlsx = os.path.join(tempfile.gettempdir(), "latest_result.xlsx")
    ctx = {"pdf": "", "xlsx": tmp_xlsx}

    hdr = tk.Frame(root, bg=PRIMARY_COLOR, height=70)
    hdr.pack(fill="x")
    tk.Label(hdr, text=f"Welcome, {user[1]}", fg="white", bg=PRIMARY_COLOR, font=(FONT_FAMILY, 20, "bold")).pack(side="left", padx=20)

    btn_frame = tk.Frame(hdr, bg=PRIMARY_COLOR)
    btn_frame.pack(side="right", padx=10)

    style = ttk.Style()
    style.theme_create("ModernTabs", parent="alt", settings={
    "TNotebook.Tab": {
        "configure": {
            "padding": [14, 8],
            "background": "#eaf4ff",
            "font": (FONT_FAMILY, 12, "bold"),
            "relief": "flat"
        },
        "map": {
            "background": [("selected", "#d0e7ff")],
            "expand": [("selected", [1, 1, 1, 0])]
        }
       }
       })
    style.theme_use("ModernTabs")

    style.theme_use('default')
    style.configure('CustomNotebook.TNotebook', background=BACKGROUND_COLOR, borderwidth=0)
    style.configure('Treeview', background='white', fieldbackground='white', borderwidth=0)
    style.map('Treeview', background=[('selected', PRIMARY_COLOR)])


    def upload_pdf():
        f = filedialog.askopenfilename(filetypes=[("PDF", "*.pdf")])
        if not f: return
        xlsx = convert_pdf_to_xlsx(f)
        shutil.copyfile(xlsx, tmp_xlsx)
        ctx.update(pdf=f, xlsx=xlsx)
        process_from_xlsx(xlsx)

    def upload_xlsx():
        f = filedialog.askopenfilename(filetypes=[("Excel", "*.xlsx")])
        if not f: return
        shutil.copyfile(f, tmp_xlsx)
        ctx["xlsx"] = f
        process_from_xlsx(f)

    def view_pdf():
        if ctx.get("pdf") and os.path.exists(ctx.get("pdf")):
            open_file(ctx["pdf"])
        else:
            messagebox.showinfo("View PDF", "Please upload a PDF first or log in with a valid file.")

    def view_xls():
        if ctx.get("xlsx") and os.path.exists(ctx.get("xlsx")):
            open_file(ctx["xlsx"])
        else:
            messagebox.showinfo("View Excel", "Please upload a file first or log in with a valid file.")


    def logout():
        show_login_screen(root)

    for text, cmd in [("Upload PDF", upload_pdf), ("Upload XLSX", upload_xlsx), ("View PDF", view_pdf), ("View Excel", view_xls), ("Logout", logout)]:
        btn = tk.Button(btn_frame, text=text, command=cmd, bg="white", font=(FONT_FAMILY, 11), relief="raised", padx=10, pady=4)
        btn.pack(side="left", padx=5)
        btn.bind("<Enter>", lambda e: e.widget.config(bg=BUTTON_HOVER, fg="white"))
        btn.bind("<Leave>", lambda e: e.widget.config(bg="white", fg="black"))

    nb = ttk.Notebook(root, style='CustomNotebook.TNotebook')

    nb.pack(expand=True, fill="both")

    dash_tab = tk.Frame(nb, bg=BACKGROUND_COLOR)
    plan_tab = tk.Frame(nb, bg=BACKGROUND_COLOR)
    career_tab = tk.Frame(nb, bg=BACKGROUND_COLOR)
    motiv_tab = tk.Frame(nb, bg=BACKGROUND_COLOR)

    nb.add(dash_tab, text="Dashboard")
    nb.add(plan_tab, text="Study Planner")
    nb.add(career_tab, text="Career Recommender")
    nb.add(motiv_tab, text="Motivation Lab")

    dash_canvas = tk.Canvas(dash_tab, bg=BACKGROUND_COLOR)
    dash_scroll = ttk.Scrollbar(dash_tab, orient="vertical", command=dash_canvas.yview)
    dash_scroll.pack(side="right", fill="y")
    dash_canvas.pack(side="left", fill="both", expand=True)
    dash_canvas.configure(yscrollcommand=dash_scroll.set)

    dash_frame = tk.Frame(dash_canvas, bg=BACKGROUND_COLOR)
    dash_canvas.create_window((0, 0), window=dash_frame, anchor="nw")

    def _configure_scroll(event):
        dash_canvas.configure(scrollregion=dash_canvas.bbox("all"))

    dash_frame.bind("<Configure>", _configure_scroll)

    # ── DASHBOARD LAYOUT  ──────────────────────────────────────────────
    #
    #  order:  summary  →  chart  →  table(+scroll)
    #

    # 1) table (short, narrow, with its own scrollbar)
    tbl_frame = tk.Frame(dash_frame, bg=BACKGROUND_COLOR)
    tbl_frame.pack(pady=(6, 10), padx=20, anchor="center")

    tbl_scroll = ttk.Scrollbar(tbl_frame, orient="vertical")
    tbl = ttk.Treeview(tbl_frame,
                    columns=("Subject", "Grade", "GPA"),
                    show="headings",
                    height=6,
                    yscrollcommand=tbl_scroll.set)
    tbl_scroll.config(command=tbl.yview)
    tbl_scroll.pack(side="right", fill="y")
    tbl.pack(side="left")

    tbl.column("Subject", width=480, anchor="w")   # adjust width to taste
    tbl.column("Grade",   width=90,  anchor="center")
    tbl.column("GPA",     width=90,  anchor="center")
    for col in ("Subject", "Grade", "GPA"):
        tbl.heading(col, text=col)

    tbl.bind("<Double-1>", lambda e: open_subject_modal(tbl, subs))



    

    # 3) GPA / Grade headline
    summary = tk.Label(dash_frame,
                    font=(FONT_FAMILY, 16, "bold"),
                    bg=BACKGROUND_COLOR)
    summary.pack(pady=(10, 6))

        # 2) composite‑chart container  (labels + image)
    chart_box = tk.Frame(dash_frame, bg=BACKGROUND_COLOR)
    chart_box.pack(pady=6)
    # ──────────────────────────────────────────────────────────────────

    p_can = tk.Canvas(plan_tab, bg=BACKGROUND_COLOR)
    p_scr = ttk.Scrollbar(plan_tab, orient="vertical", command=p_can.yview)
    p_frame = tk.Frame(p_can, bg=BACKGROUND_COLOR)
    p_frame.bind("<Configure>", lambda e: p_can.configure(scrollregion=p_can.bbox("all")))
    p_can.create_window((0, 0), window=p_frame, anchor="nw")
    p_can.configure(yscrollcommand=p_scr.set)
    p_can.pack(side="left", fill="both", expand=True)
    p_scr.pack(side="right", fill="y")

        # ---------- Processing core ----------
    def process_from_xlsx(xlsx_path: str):
        # ── 1. Parse + grade
        subs, sem, _ = parse_xlsx_to_subjects(xlsx_path)
        subs, gpa = calculate_gpa_and_grades(subs)

        # 🔧 Fix: calculate total marks before saving to DB
        for s in subs:
            s["total"] = s.get("theory", 0) + s.get("practical", 0) + s.get("sla", 0)
            s["max_total"] = s.get("theory_max", 0) + s.get("practical_max", 0) + s.get("sla_max", 0)
        save_result(user[0], subs, sem)

        # ── 2. Fill table & header
        tbl.delete(*tbl.get_children())
        for s in subs:
            tbl.insert("", "end",
                       values=(s["subject"], s["grade"], f"{s['gpa_weight']:.1f}"))
        summary.config(text=f"GPA {gpa:.2f}   |   Grade {grade_from_gpa(gpa)}")

        # ── 3. Composite dashboard (6 charts) ---------------------------
        for w in chart_box.winfo_children():
            w.destroy()

        img_path, best_subj, weak_subj = make_composite(subs, [], sem, user[0])

        # scale to max‑width 900 px (keeps aspect ratio)
        from PIL import Image
        dash_w = min(1000, root.winfo_width()-80) or 100
        chart_img = Image.open(img_path)
        ratio = dash_w / chart_img.width
        chart_img = chart_img.resize((int(chart_img.width*ratio),
                                    int(chart_img.height*ratio)),
                                    Image.LANCZOS)
        ph = ImageTk.PhotoImage(chart_img)

        # labels + image
        tk.Label(chart_box, text=f"Strongest: {best_subj}",
                font=(FONT_FAMILY, 12, "bold"),
                fg="green", bg=BACKGROUND_COLOR).pack()
        tk.Label(chart_box, text=f"Weakest : {weak_subj}",
                font=(FONT_FAMILY, 12, "bold"),
                fg="red",   bg=BACKGROUND_COLOR).pack(pady=(0,4))
        tk.Label(chart_box, image=ph, bg=BACKGROUND_COLOR).pack()
        chart_box.image = ph                    # keep reference


        # ── 4. Study‑planner refresh -----------------------------------
        _clear(p_frame)
        plan = load_saved_plan() or generate_weekly_plan(subs)
        tk.Label(p_frame,
                 text="7‑Day Smart Study Planner",
                 font=(FONT_FAMILY, 18, "bold"),
                 fg=PRIMARY_COLOR, bg=BACKGROUND_COLOR).pack(pady=15)

        for day, tasks in plan.items():
            card = tk.Frame(p_frame, bg="white", bd=2,
                            relief="ridge", padx=12, pady=8)
            card.pack(fill="x", padx=25, pady=6)

            tk.Label(card, text=f"Day {day}",
                     font=(FONT_FAMILY, 14, "bold"), bg="white").pack(anchor="w")

            for t in tasks:
                tk.Label(card, text=f"📘 {t['subject']}",
                         font=(FONT_FAMILY, 12, "bold"), bg="white").pack(anchor="w")
                tk.Label(card, text=f" • Topic : {t['topic']}", bg="white"
                         ).pack(anchor="w", padx=20)
                tk.Label(card, text=f" • Tip   : {t['tip']}",  bg="white",
                         wraplength=750, justify="left").pack(anchor="w", padx=20)
                for vid in t["videos"]:
                    link = tk.Label(card, text="🔗 "+vid["title"], fg="#15559a",
                                    cursor="hand2", bg="white", wraplength=730)
                    link.pack(anchor="w", padx=40)
                    link.bind("<Button-1>", lambda e,u=vid["url"]: open_file(u))

        # career & motivation tabs
        build_career_tab(career_tab, subs)
        build_motivation_tab(motiv_tab, subs, gpa)


    if os.path.exists(tmp_xlsx):
        process_from_xlsx(tmp_xlsx)
    else:
        db_rows = fetch_results(user[0])
        if db_rows:
            sem = db_rows[0][0]
            subs = []
            for r in db_rows:
                subs.append({
                    "subject": r[1],
                    "theory": r[2], "theory_max": 80,
                    "practical": r[4], "practical_max": 20,
                    "sla": 0, "sla_max": 0,
                    "credits": r[6],
                    "total": r[7],
                    "grade": r[8],
                    "gpa_weight": r[9]
                })
            _, gpa = calculate_gpa_and_grades(subs)
            save_result(user[0], subs, sem)
            process_from_xlsx(tmp_xlsx if os.path.exists(tmp_xlsx) else xlsx_path_placeholder())
        else:
            messagebox.showinfo("Note", "Upload your marks PDF/XLSX to get started.")

    notify_pending_tasks()

def xlsx_path_placeholder():
    return os.path.join(tempfile.gettempdir(), "empty.xlsx")


# ══════════════════════════ CAREER TAB  (unchanged from you) ═════════════
def build_career_tab(tab, subjects):
    # ... (same career‑tab code you already have) ...
    pass   # keep existing implementation

# ═════════════════════════ MOTIVATION TAB  (unchanged) ═══════════════════
def build_motivation_tab(tab, subjects, current_gpa):
    # ... (same motivation‑tab code you already have) ...
    pass   # keep existing implementation


# ═════════════════════════ CAREER TAB ═════════════════════════════
def build_career_tab(tab, subjects):
    from PIL import Image  # local import for speed
    _clear(tab)
    c_can = tk.Canvas(tab, bg=BACKGROUND_COLOR, highlightthickness=0)
    c_scr = ttk.Scrollbar(tab, orient="vertical", command=c_can.yview)
    c_fr  = tk.Frame(c_can, bg=BACKGROUND_COLOR)
    c_fr.bind("<Configure>", lambda e: c_can.configure(scrollregion=c_can.bbox("all")))
    c_can.create_window((0,0), window=c_fr, anchor="nw")
    c_can.configure(yscrollcommand=c_scr.set)
    c_can.pack(side="left", fill="both", expand=True); c_scr.pack(side="right", fill="y")

    tk.Label(c_fr, text="🎯 Career Recommendations",
             font=(FONT_FAMILY,24,"bold"), fg=PRIMARY_COLOR,
             bg=BACKGROUND_COLOR).pack(pady=25)

    careers = recommend_careers(subjects)
    if not careers:
        tk.Label(c_fr, text="Upload more results for tailored careers.",
                 font=(FONT_FAMILY,14), bg=BACKGROUND_COLOR).pack(pady=20); return

    def icon_line(parent, icon, txt, bold=False):
        row=tk.Frame(parent,bg=parent["bg"]); row.pack(anchor="w",pady=2)
        ip=os.path.join(IMG_DIR,icon)
        if os.path.exists(ip):
            ico=ImageTk.PhotoImage(Image.open(ip).resize((26,26)))
            tk.Label(row,image=ico,bg=parent["bg"]).pack(side="left",padx=4); row.image=ico
        tk.Label(row,text=txt,font=(FONT_FAMILY,12,"bold" if bold else "normal"),
                 bg=parent["bg"]).pack(side="left")

    for car in careers:
        bg="#eaf6ff" if car is careers[0] else "white"
        card=tk.Frame(c_fr,bg=bg,bd=2,relief="ridge",padx=18,pady=15)
        card.pack(fill="x",padx=120,pady=25)

        left=tk.Frame(card,bg=bg); left.pack(side="left",fill="both",expand=True)
        right=tk.Frame(card,bg=bg,width=300); right.pack(side="right")

        tk.Label(left,text="💼 "+car['name'],font=(FONT_FAMILY,17,"bold"),
                 fg="#1b4f72",bg=bg).pack(anchor="w",pady=(0,6))
        icon_line(left,"fit_score_icon.png",f"Fit Score: {car['fit']}%",bold=True)
        icon_line(left,"top_subject_icon.png",f"Top Subject: {car['top_subject']}")

        if car["skills"]:
            icon_line(left,"skills_icon.png","Key Skills:",bold=True)
            for s in car["skills"]:
                tk.Label(left,text="• "+s,font=(FONT_FAMILY,12),
                         bg=bg,padx=28).pack(anchor="w")

        icon_line(left,"courses_icon.png","Paid Courses:",bold=True)
        for t,u in car["courses"]:
            link=tk.Label(left,text="🔗 "+t,fg="#15559a",cursor="hand2",
                          font=(FONT_FAMILY,12,"underline"),bg=bg,wraplength=600)
            link.pack(anchor="w",padx=28); link.bind("<Button-1>",lambda e,l=u:open_file(l))

        img=os.path.join(IMG_DIR,_slug(car['name'])+".png")
        if os.path.exists(img):
            raw=Image.open(img).resize((280,280))
            mask=Image.new("L",raw.size,0)
            ImageDraw.Draw(mask).ellipse((0,0,*raw.size),fill=255)
            raw=raw.filter(ImageFilter.GaussianBlur(0.8)); raw.putalpha(mask)
            ph=ImageTk.PhotoImage(raw.convert("RGBA"))
            tk.Label(right,image=ph,bg=bg).pack(padx=10,pady=10); right.image=ph

# ═════════════════════ MOTIVATION LAB (Score Booster) ═════════════
def build_motivation_tab(tab, subjects, current_gpa):
    from core.score_booster import simulate_gpa_with_boost
    _clear(tab)
    can=tk.Canvas(tab,bg=BACKGROUND_COLOR); scr=ttk.Scrollbar(tab,orient="vertical",command=can.yview)
    fr=tk.Frame(can,bg=BACKGROUND_COLOR)
    fr.bind("<Configure>",lambda e:can.configure(scrollregion=can.bbox("all")))
    can.create_window((0,0),window=fr,anchor="nw"); can.configure(yscrollcommand=scr.set)
    can.pack(side="left",fill="both",expand=True); scr.pack(side="right",fill="y")

    tk.Label(fr,text="🧠 Motivation Lab – GPA Simulator",
             font=(FONT_FAMILY,24,"bold"),fg=PRIMARY_COLOR,bg=BACKGROUND_COLOR).pack(pady=22)

    box=tk.Frame(fr,bg="white",bd=2,relief="ridge",padx=20,pady=20); box.pack(padx=120,pady=20)
    tk.Label(box,text="Select % boost per subject:",font=(FONT_FAMILY,13,"bold"),
             bg="white").pack(pady=(0,12))

    boost_vars={}
    for s in subjects:
        row=tk.Frame(box,bg="white"); row.pack(fill="x",pady=4)
        tk.Label(row,text=s["subject"],font=(FONT_FAMILY,11,"bold"),
                 bg="white",width=34,anchor="w").pack(side="left")
        var=tk.IntVar(value=0); boost_vars[s["subject"]]=var
        tk.Spinbox(row,from_=0,to=30,increment=5,width=5,textvariable=var).pack(side="left",padx=4)
        tk.Label(row,text="%",bg="white").pack(side="left")

    # target slider
    tgt_frame=tk.Frame(box,bg="white"); tgt_frame.pack(pady=14)
    tk.Label(tgt_frame,text="🎯 Target GPA:",font=(FONT_FAMILY,12,"bold"),bg="white").pack(side="left",padx=4)
    tgt=tk.DoubleVar(value=current_gpa)
    tk.Scale(tgt_frame,from_=current_gpa,to=10,resolution=0.1,variable=tgt,
             orient="horizontal",length=260,troughcolor="#d0e0f0",
             bg="white",highlightthickness=0).pack(side="left")

    insight=tk.Label(box,font=(FONT_FAMILY,12,"bold"),bg="white",fg="green",wraplength=700,justify="center")
    insight.pack(pady=10)
    chart_lbl=tk.Label(box,bg="white"); chart_lbl.pack()
    skills_lbl=tk.Label(box,bg="white",font=(FONT_FAMILY,11),wraplength=700,justify="center")
    skills_lbl.pack(pady=4)

    def _render(new_gpa, boosts, title):
        delta=new_gpa-current_gpa
        insight.config(text=f"{title}\nGPA {current_gpa:.2f} → {new_gpa:.2f}  (Δ {delta:+.2f})")
        plt.figure(figsize=(3.2,2.4))
        plt.bar(["Current","Boosted"],[current_gpa,new_gpa],color=["#3498db","#2ecc71"])
        plt.ylim(0,10); plt.tight_layout()
        p=os.path.join(IMG_DIR,"boost_chart.png"); plt.savefig(p); plt.close()
        ph=ImageTk.PhotoImage(Image.open(p)); chart_lbl.config(image=ph); chart_lbl.image=ph
        skills=set()
        for sub in boosts: skills.update(SUBJECT_SKILLS.get(sub,[]))
        skills_lbl.config(text="🚀 Strengthened Skills: "+", ".join(skills) if skills else "")

    def simulate():
        boosts={s:v.get() for s,v in boost_vars.items() if v.get()>0}
        if not boosts: messagebox.showinfo("Info","Choose at least one boost."); return
        new_gpa=simulate_gpa_with_boost(subjects,boosts); _render(new_gpa,boosts,"📈 Simulation")

    def reach_target():
        target=tgt.get(); boosts={}; new_gpa=current_gpa
        for s in sorted(subjects,key=lambda x:x['gpa_weight']):
            if new_gpa>=target: break
            boosts[s['subject']]=boosts.get(s['subject'],0)+10
            new_gpa=simulate_gpa_with_boost(subjects,boosts)
        for sub,var in boost_vars.items(): var.set(boosts.get(sub,0))
        _render(new_gpa,boosts,"🎯 Target Result")

    btn_row=tk.Frame(box,bg="white"); btn_row.pack(pady=6)
    tk.Button(btn_row,text="Simulate GPA",bg=PRIMARY_COLOR,fg="white",
              font=(FONT_FAMILY,11,"bold"),command=simulate).pack(side="left",padx=6)
    tk.Button(btn_row,text="Reach Target GPA",bg="#8e44ad",fg="white",
              font=(FONT_FAMILY,11),command=reach_target).pack(side="left",padx=6)
# ──────────────────────────────────────────────────────
# Helper for clean subject line in Study Planner
def subj_line(t):
    """Helper to keep label code tidy."""
    return f"{t['subject']}"

# ═══════════════ SUBJECT DETAIL POP‑UP ═══════════════════════════
def ai_subject_advice(subject, grade):
    prompt=(f"Give a short 3‑line academic tip for a diploma student who "
            f"scored grade {grade} in {subject}. Focus on revision/practice only.")
    try:
        res=openai.ChatCompletion.create(
            model="gpt-3.5-turbo",
            messages=[{"role":"user","content":prompt}],
            max_tokens=60,temperature=0.5)
        return res.choices[0].message.content.strip()
    except Exception:
        return "Revise core concepts and practise sample problems."

def open_subject_modal(tree, subjects):
    sel=tree.focus()
    if not sel: return
    name, grade, gpa = tree.item(sel,"values")
    sub=next((s for s in subjects if s["subject"]==name),None)
    if not sub: return
    t_max,p_max,s_max=sub["theory_max"],sub["practical_max"],sub["sla_max"]
    t_obt,p_obt,s_obt=sub["theory"],sub["practical"],sub["sla"]
    tot_max=t_max+p_max+s_max; tot_obt=t_obt+p_obt+s_obt; pct=tot_obt/tot_max*100 if tot_max else 0

    win=tk.Toplevel(); win.title(name); win.geometry("760x660"); win.configure(bg=BACKGROUND_COLOR)
    tk.Label(win,text=name,font=(FONT_FAMILY,20,"bold"),
             fg=PRIMARY_COLOR,bg=BACKGROUND_COLOR).pack(pady=8)
    tk.Label(win,text=f"Grade {grade}   |   GPA {gpa}",font=(FONT_FAMILY,14),
             bg=BACKGROUND_COLOR).pack()
    tk.Label(win,text=f"{pct:.1f}% overall",font=(FONT_FAMILY,13),
             bg=BACKGROUND_COLOR).pack(pady=(0,12))

    tk.Label(win,text="AI Advice:",font=(FONT_FAMILY,12,"bold"),bg=BACKGROUND_COLOR).pack(anchor="w",padx=30)
    tk.Label(win,text=ai_subject_advice(name,grade),wraplength=720,justify="left",
             bg=BACKGROUND_COLOR).pack(anchor="w",padx=50,pady=(0,10))

    if float(gpa)>=9:
        tk.Label(win,text="🏅 Distinction!",font=(FONT_FAMILY,14),
                 fg="green",bg=BACKGROUND_COLOR).pack(pady=4)

    # charts
    fig=plt.figure(figsize=(7,5)); gs=fig.add_gridspec(2,2)
    # stacked bar
    ax1=fig.add_subplot(gs[0,0]); ax1.barh(["Total"],[tot_max],color="#d0d0d0")
    ax1.barh(["Total"],[tot_obt],color="#4fa4ff"); ax1.set_xlim(0,tot_max)
    ax1.set_title("Stacked Marks"); ax1.set_yticks([])
    # gauge
    ax2=fig.add_subplot(gs[0,1],polar=True); ax2.set_theta_offset(3.14); ax2.set_theta_direction(-1)
    ax2.barh(0,pct/100*3.14,height=1,color="#ff9933"); ax2.set_xticks([]); ax2.set_yticks([])
    ax2.set_title("Percentage Gauge",pad=20)
    # radar
    labs=["Theory","Practical","SLA"]; vals=[
        t_obt/t_max if t_max else 0,
        p_obt/p_max if p_max else 0,
        s_obt/s_max if s_max else 0]; vals+=vals[:1]
    ang=[n/3*2*3.1415 for n in range(3)]+[0]
    ax3=fig.add_subplot(gs[1,:],polar=True); ax3.plot(ang,vals,"o-",lw=2); ax3.fill(ang,vals,alpha=0.25)
    ax3.set_thetagrids([a*180/3.1415 for a in ang[:-1]],labs); ax3.set_ylim(0,1)
    ax3.set_title("Component Balance")
    fig.tight_layout()

    canvas=FigureCanvasTkAgg(fig,master=win); canvas.draw(); canvas.get_tk_widget().pack()
    tk.Button(win,text="Close",command=win.destroy).pack(pady=8)
