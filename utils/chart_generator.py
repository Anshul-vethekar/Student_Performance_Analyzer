# utils/chart_generator.py
import matplotlib.pyplot as plt
import numpy as np
import os, textwrap
from datetime import datetime

IMG_DIR = "assets/images"
os.makedirs(IMG_DIR, exist_ok=True)

# ───────────────────────── helpers ──────────────────────────
def wrap_label(txt: str, width: int = 10) -> str:          # ← tighter wrap
    """Break long subject names into 2 short lines."""
    return "\n".join(textwrap.wrap(txt, width=width))

# ─────────────────────── composite maker ────────────────────
def make_composite(subjects, gpa_by_sem, semester, user_id):
    tag  = f"user{user_id}_{semester.replace(' ', '_')}"
    path = os.path.join(IMG_DIR, f"{tag}_dashboard.png")

    # ---------- data ---------------------------------------
    raw_labels  = [s["subject"] for s in subjects]
    subj_labels = [wrap_label(s) for s in raw_labels]
    pct         = [round((s["total"]/s["max_total"])*100, 2) if s["max_total"] else 0
                   for s in subjects]
    grades      = [s["grade"] for s in subjects]

    best_subj = raw_labels[np.argmax(pct)]
    weak_subj = raw_labels[np.argmin(pct)]

    # ---------- figure -------------------------------------
    fig_h = 20                       # a touch taller
    fig_w = 18
    fig, axs = plt.subplots(4, 2, figsize=(fig_w, fig_h))
    axs = axs.flatten()

    # 0 ── Bar
    axs[0].bar(subj_labels, pct, color="#4fa4ff")
    axs[0].set_title("Marks per Subject (%)", fontsize=12, pad=6)
    axs[0].set_ylabel("Percentage")
    axs[0].tick_params(axis="x", rotation=0, labelsize=9)

    # 1 ── Pie
    uniq = list(set(grades))
    axs[1].pie([grades.count(g) for g in uniq], labels=uniq, autopct="%1.0f%%")
    axs[1].set_title("Grade Distribution", fontsize=12, pad=6)

    # 2 ── Radar
         # 2 ── Radar
    angles = np.linspace(0, 2*np.pi, len(subj_labels), endpoint=False).tolist()
    pct_r  = pct + pct[:1]
    ang_r  = angles + angles[:1]

    ax_r = plt.subplot(4, 2, 3, polar=True, frameon=False)  # ← 🧠 this disables the rectangular border

    ax_r.plot(ang_r, pct_r, "o-", linewidth=2, color="#f39c12")
    ax_r.fill(ang_r, pct_r, alpha=0.25, color="#f39c12")

    ax_r.set_thetagrids(np.degrees(angles), subj_labels, fontsize=8)
    ax_r.tick_params(pad=12)
    ax_r.set_ylim(0, 100)
    ax_r.set_title("Subject Performance (Radar)", fontsize=12, pad=18)



    # 3 ── Target vs Actual (Bullet)
    bar_labels = [wrap_label(s, width=14) for s in raw_labels]
    axs[3].barh(bar_labels, pct, color="#4fa4ff", height=0.45)
    axs[3].barh(bar_labels, [80]*len(bar_labels),
                color="#d0d0d0", alpha=0.35, height=0.45)
    axs[3].set_title("Target vs Actual (80%)", fontsize=12, pad=8)
    axs[3].set_xlabel("Percentage")
    axs[3].invert_yaxis()

    # 4 ── Heat‑map
    heat = np.array(pct).reshape(1, len(pct))
    axs[4].imshow(heat, cmap="Blues", aspect="auto")
    axs[4].set_xticks(np.arange(len(subj_labels)))
    axs[4].set_xticklabels(subj_labels, fontsize=9)
    axs[4].set_yticks([])
    axs[4].set_title("Consistency Tracker", fontsize=12, pad=6)

    # 5 ── GPA per Subject
    axs[5].plot(subj_labels, [s["gpa_weight"] for s in subjects],
                marker="o", color="#8e44ad")
    axs[5].set_ylim(0, 10)
    axs[5].set_title("GPA per Subject", fontsize=12, pad=6)
    axs[5].set_ylabel("GPA")
    axs[5].tick_params(axis="x", rotation=0, labelsize=9)

    # 6 & 7: remove empty slots for cleaner grid
    for idx in (6, 7):
        fig.delaxes(axs[idx])

    # ---------- spacing tweaks ------------------------------------------
    fig.subplots_adjust(hspace=0.6)   # ↑ vertical breathing room
    fig.tight_layout(rect=[0, 0.03, 1, 0.96])
    fig.suptitle(
        f"Performance Dashboard  •  {datetime.now():%d‑%b‑%Y}",
        fontsize=14,
    )

    plt.savefig(path, bbox_inches="tight", dpi=150)
    plt.close()
    return path, best_subj, weak_subj
