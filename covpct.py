"""Line % ба Branch %-ийг тусад нь хэвлэнэ (pytest-cov-ийн "Cover" багана хоёрыг нийлүүлсэн нэг тоо).
Хэрэглээ: python covpct.py results/cov-pynguin.json"""
import json
import sys

t = json.load(open(sys.argv[1]))["totals"]
line = 100 * t["covered_lines"] / t["num_statements"]
branch = 100 * t["covered_branches"] / t["num_branches"] if t["num_branches"] else 100.0
print(f"{sys.argv[1]}: Line {t['covered_lines']}/{t['num_statements']} = {line:.1f}%  "
      f"Branch {t['covered_branches']}/{t['num_branches']} = {branch:.1f}%")
