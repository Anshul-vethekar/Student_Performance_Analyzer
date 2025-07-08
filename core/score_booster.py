
# core/score_booster.py
from typing import List, Dict

def simulate_gpa_with_boost(subjects: List[Dict], boosts: Dict[str, float]) -> float:
    """
    subjects : list produced by analyzer (needs 'subject', 'gpa_weight', 'credits')
    boosts   : {'subject name': 5, ...}  # percent increase on GPA weight
    """
    total_credits = total_points = 0.0
    for s in subjects:
        credit = s.get("credits", 1)
        gpa    = s["gpa_weight"]
        bump   = boosts.get(s["subject"], 0)
        boosted = min(gpa + gpa * bump / 100, 10)   # cap at 10
        total_points  += boosted * credit
        total_credits += credit
    return round(total_points / total_credits, 2) if total_credits else 0.0

