# -*- coding: utf-8 -*-
"""
Task data for the Fight-COVID19 Project
"""

tasks_data = {
    "TY1":  ([],            (20, 30, 40)),
    "TY2":  (["TY1"],       (40, 60, 80)),
    "TY3":  (["TY1"],       (60, 90, 120)),
    "TY4":  (["TY1"],       (60, 90, 120)),
    "TY5":  (["TY2","TY3"], (60, 90, 120)),
    "TY6":  (["TY4"],       (60, 90, 120)),
    "TY7":  (["TY5"],       (60, 90, 120)),
    "TY8":  (["TY5"],       (40, 60, 260)),
    "TY9":  (["TY6"],       (40, 60, 260)),
    "TY10": (["TY7","TY8"], (30, 60, 90)),
    "TY11": (["TY9"],       (20, 30, 220)),
    "TY12": (["TY10","TY11"], (40, 60, 80)),
}

# Task descriptions (names)
task_names = {
    "TY1": "Ανάλυση\nΑναγκών",
    "TY2": "Σχεδιασμός\nΣυστήματος",
    "TY3": "Ανάπτυξη\nΒάσης Δεδομένων",
    "TY4": "Ανάπτυξη\nΔιεπαφής",
    "TY5": "Ολοκλήρωση\nΣυστήματος",
    "TY6": "Έλεγχος\nΔιεπαφής",
    "TY7": "Δοκιμές\nΣυστήματος",
    "TY8": "Τεκμηρίωση",
    "TY9": "Εκπαίδευση\nΧρηστών",
    "TY10": "Τελικές\nΔοκιμές",
    "TY11": "Προετοιμασία\nΠαράδοσης",
    "TY12": "Παράδοση\nΈργου",
}

# Employee data
employees = {
    "A": {"availability": 1.0, "salary": 2000},  # Senior
    "B": {"availability": 1.0, "salary": 2000},  # Senior
    "C": {"availability": 1.0, "salary": 1000},  # Junior
    "D": {"availability": 1.0, "salary": 1000},  # Junior
}

SENIOR_EMPLOYEES = ["A", "B"]
JUNIOR_EMPLOYEES = ["C", "D"]
DAYS_PER_MONTH = 30
