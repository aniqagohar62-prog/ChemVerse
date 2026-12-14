from pathlib import Path
p=Path(r"C:\Desktop\ChemVerse\src\frontend\src\app\page.tsx")
s=p.read_text(encoding="utf-8")
old='onClick={() => selectCalculator(id as Calculator)}'
new='''onClick={() => {
                const samples: Record<string, string> = {
                  titration_acid_base: '{"analyte_concentration":0.1,"analyte_concentration_unit":"M","analyte_volume":25,"analyte_volume_unit":"mL","titrant_concentration":0.1,"titrant_concentration_unit":"M","analyte_equivalence_factor":1,"titrant_equivalence_factor":1,"titrant_added_volume":25,"titrant_added_volume_unit":"mL"}',
                  titration_molarity: '{"amount":2,"amount_unit":"mmol","solution_volume":100,"volume_unit":"mL"}',
                  titration_normality: '{"molarity":0.1,"molarity_unit":"M","n_factor":2}',
                  equivalent_weight: '{"formula":"H2SO4","n_factor":2}',
                  titration_endpoint: '{"analyte_concentration":0.1,"analyte_concentration_unit":"M","analyte_volume":25,"analyte_volume_unit":"mL","titrant_concentration":0.1,"titrant_concentration_unit":"M","endpoint_volume":25.1,"endpoint_volume_unit":"mL"}',
                  titration_curve: '{"curve_type":"strong_acid_strong_base","analyte_concentration":0.1,"analyte_concentration_unit":"M","analyte_volume":25,"analyte_volume_unit":"mL","titrant_concentration":0.1,"titrant_concentration_unit":"M","points":81}',
                  unknown_concentration: '{"titrant_concentration":0.1,"titrant_concentration_unit":"M","titrant_volume":20,"titrant_volume_unit":"mL","analyte_volume":25,"analyte_volume_unit":"mL","analyte_equivalence_factor":1,"titrant_equivalence_factor":1}'
                };
                setTitrationPayload(samples[id] ?? "{}");
                selectCalculator(id as Calculator);
              }}'''
if old not in s: raise SystemExit("Tool-card handler anchor not found")
s=s.replace(old,new,1)
p.write_text(s,encoding="utf-8")
print("Added a validated starter request for each titration tool.")
