# gui/career_ui.py
import tkinter as tk, os, re
from PIL import Image, ImageTk, ImageDraw, ImageFilter
from core.career import recommend_careers
from utils.helpers import open_file
from config.constants import BACKGROUND_COLOR, PRIMARY_COLOR, FONT_FAMILY

def _slug(txt): return re.sub(r'[^a-z0-9]','',txt.lower())

def _blur_circle(path, size=(240,240)):
    img=Image.open(path).resize(size)
    mask=Image.new("L",size,0); ImageDraw.Draw(mask).ellipse((0,0,*size),fill=255)
    img.putalpha(mask); img=img.filter(ImageFilter.GaussianBlur(0.5))
    return ImageTk.PhotoImage(img)

def _line(parent, ico, txt, bold=False):
    row=tk.Frame(parent,bg="white"); row.pack(anchor="w",pady=1)
    if os.path.exists(ico):
        ph=ImageTk.PhotoImage(Image.open(ico).resize((22,22)))
        lbl=tk.Label(row,image=ph,bg="white"); lbl.image=ph; lbl.pack(side="left")
    tk.Label(row,text=txt,font=(FONT_FAMILY,12,"bold" if bold else "normal"),
             bg="white").pack(side="left", padx=4)

def build_career_tab(tab, subjects):
    import_path=lambda f: os.path.join("assets","images",f)
    for w in tab.winfo_children(): w.destroy()
    tk.Label(tab,text="🎯 Career Recommendations",bg=BACKGROUND_COLOR,
             fg=PRIMARY_COLOR,font=(FONT_FAMILY,24,"bold")).pack(pady=20)
    for car in recommend_careers(subjects):
        bg="#f0f8ff" if car["fit"]==max(c["fit"] for c in recommend_careers(subjects)) else "white"
        card=tk.Frame(tab,bg=bg,bd=2,relief="ridge",padx=16,pady=12); card.pack(fill="x",padx=80,pady=20)
        left=tk.Frame(card,bg=bg); right=tk.Frame(card,bg=bg,width=260)
        left.pack(side="left",fill="both",expand=True,padx=(0,10)); right.pack(side="right")
        tk.Label(left,text=f"💼 {car['name']}",bg=bg,fg="#1b4f72",
                 font=(FONT_FAMILY,16,"bold")).pack(anchor="w",pady=(0,6))
        _line(left, import_path("fit_score_icon.png"), f"Fit Score: {car['fit']}%", True)
        _line(left, import_path("top_subject_icon.png"), f"Top Subject: {car['top_subject']}")
        if car["skills"]:
            _line(left, import_path("skills_icon.png"), "Key Skills:", True)
            for s in car["skills"]:
                tk.Label(left,text="• "+s,font=(FONT_FAMILY,11),bg=bg,padx=24).pack(anchor="w")
        _line(left, import_path("courses_icon.png"), "Paid Courses:", True)
        for title,url in car["courses"]:
            link=tk.Label(left,text="🔗 "+title,fg="#15559a",cursor="hand2",
                          font=(FONT_FAMILY,11,"underline"),bg=bg,wraplength=600)
            link.pack(anchor="w",padx=24); link.bind("<Button-1>",lambda e,u=url:open_file(u))
        img_path=import_path(_slug(car["name"])+".png")
        if os.path.exists(img_path):
            ph=_blur_circle(img_path); lbl=tk.Label(right,image=ph,bg=bg); lbl.image=ph; lbl.pack(padx=5,pady=5)
