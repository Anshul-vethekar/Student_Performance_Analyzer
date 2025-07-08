# core/booster.py
import tkinter as tk, math
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import matplotlib.pyplot as plt
from config.constants import BACKGROUND_COLOR, PRIMARY_COLOR, FONT_FAMILY

def build_motivation_tab(tab, subjects):
    for w in tab.winfo_children(): w.destroy()
    tk.Label(tab,text="🚀 Motivation Lab",bg=BACKGROUND_COLOR,
             fg=PRIMARY_COLOR,font=(FONT_FAMILY,24,"bold")).pack(pady=15)

    # Current GPA
    cur_gpa=sum(s["gpa_weight"]*s["credits"] for s in subjects)/sum(s["credits"] for s in subjects)
    stats=tk.Label(tab,text=f"Current GPA: {cur_gpa:.2f}",bg=BACKGROUND_COLOR,
                   font=(FONT_FAMILY,14)); stats.pack(pady=5)

    # --- Slider ---
    tk.Label(tab,text="🎯 Set Target GPA",font=(FONT_FAMILY,13,"bold"),
             bg=BACKGROUND_COLOR).pack()
    slider=tk.Scale(tab,from_=cur_gpa,to=10,orient="horizontal",resolution=0.1,
                    length=350,bg=BACKGROUND_COLOR,highlightthickness=0)
    slider.set(min(10,cur_gpa+0.5)); slider.pack()

    # --- bar chart placeholder ---
    fig,ax=plt.subplots(figsize=(6,3)); canvas=FigureCanvasTkAgg(fig,master=tab)
    canvas.get_tk_widget().pack(pady=15)

    def update_chart():
        target=slider.get()
        needed=[max(0,(target-s["gpa_weight"])) for s in subjects]
        ax.clear()
        ax.bar([s["subject"] for s in subjects],needed,color="#ff9933")
        ax.set_ylabel("GPA Boost Needed")
        ax.set_ylim(0,max(1,max(needed)+0.2))
        ax.set_xticklabels([s["subject"] for s in subjects],rotation=30,ha="right",fontsize=8)
        ax.set_title(f"Boost Required to reach GPA {target:.1f}")
        fig.tight_layout(); canvas.draw()
        stats.configure(text=f"Current GPA: {cur_gpa:.2f}   →  Target: {target:.1f}")

    slider.bind("<ButtonRelease-1>",lambda e: update_chart())
    update_chart()
