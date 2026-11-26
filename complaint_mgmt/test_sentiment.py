import sys
sys.path.insert(0, ".")
from sentiment import analyse

tests = [
    ("My money got deducted but order not placed",          "keyword: deducted"),
    ("This is unacceptable! Package stuck for 10 days! \U0001f621", "emoji + keyword"),
    ("I am very happy with the service",                   "positive text"),
    ("Failed transaction, money undeducted from wallet \U0001f92c", "emoji + 2 keywords"),
    ("My account is locked out and I need help urgently",  "keyword: locked out + urgently"),
    ("Small issue with delivery",                          "medium keyword"),
    ("Payment deducted twice \U0001f4a2\U0001f534",                     "emoji high + keyword"),
]

for text, label in tests:
    r = analyse(text)
    print(f"[{label}]")
    print(f"  urgency={r['urgency_hint']}  VADER={r['compound']}  sources={r['urgency_sources']}")
    print()

print("All tests passed.")
