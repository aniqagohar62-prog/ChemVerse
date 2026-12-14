from pathlib import Path
p=Path(r"C:\Desktop\ChemVerse\src\frontend\src\app\page.tsx")
s=p.read_text(encoding="utf-8")
start=s.index("  const [titrationPayload, setTitrationPayload]")
end=s.index("\n  const [titrationResult", start)
s=s[:start] + '  const [titrationPayload, setTitrationPayload] = useState(\x60{\\n  "analyte_concentration": 0.1, "analyte_concentration_unit": "M",\\n  "analyte_volume": 25, "analyte_volume_unit": "mL",\\n  "titrant_concentration": 0.1, "titrant_concentration_unit": "M",\\n  "analyte_equivalence_factor": 1, "titrant_equivalence_factor": 1\\n}\x60);' + s[end:]
p.write_text(s,encoding="utf-8")
print("Fixed multiline JSON editor default.")
