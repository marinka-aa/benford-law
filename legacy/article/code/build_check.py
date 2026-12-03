"""Static project checks used before sharing the manuscript."""
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parent.parent
main = (ROOT / "main.tex").read_text(encoding="utf-8")
bib = (ROOT / "references.bib").read_text(encoding="utf-8")
assert "Author name to be inserted" not in main
assert "before submission" not in main.lower()
assert "TODO" not in main
assert "empirical_outputs" not in main
assert (ROOT / "results" / "first_digit_comparison.png").exists()
assert (ROOT / "results" / "manifest.json").exists()
assert (ROOT / "manuscript" / "benford_article.pdf").exists()
assert main.count("{") == main.count("}")
assert main.count("$") % 2 == 0
cited = set(k for group in re.findall(r"\\cite[pt]\{([^}]*)\}", main) for k in group.split(","))
keys = set(re.findall(r"@\w+\{([^,]+),", bib))
missing = cited - keys
assert not missing, f"Missing bibliography keys: {sorted(missing)}"
print("static checks passed")
