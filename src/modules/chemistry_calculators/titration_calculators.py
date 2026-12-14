"""Titration calculations with explicit stoichiometric and equilibrium assumptions."""
from __future__ import annotations

from dataclasses import dataclass
import math
from typing import Literal

from .molecular_weight import calculate_molecular_weight


class TitrationInputError(ValueError):
    """Raised for invalid titration inputs or unsupported models."""


def _positive(value: object, label: str) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise TitrationInputError(f"{label} must be numeric.")
    x = float(value)
    if not math.isfinite(x) or x <= 0:
        raise TitrationInputError(f"{label} must be positive and finite.")
    return x


def _nonnegative(value: object, label: str) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise TitrationInputError(f"{label} must be numeric.")
    x = float(value)
    if not math.isfinite(x) or x < 0:
        raise TitrationInputError(f"{label} must be finite and non-negative.")
    return x


def _volume_l(value: float, unit: str, label: str) -> float:
    factors = {"L": 1.0, "mL": 1e-3, "uL": 1e-6}
    if unit not in factors:
        raise TitrationInputError(f"{label} unit must be L, mL, or uL.")
    result = _positive(value, label) * factors[unit]
    if not math.isfinite(result) or result <= 0:
        raise TitrationInputError(f"{label} is outside the supported numeric range.")
    return result


def _concentration_m(value: float, unit: str, label: str) -> float:
    factors = {"M": 1.0, "mM": 1e-3, "uM": 1e-6}
    if unit not in factors:
        raise TitrationInputError(f"{label} unit must be M, mM, or uM.")
    result = _positive(value, label) * factors[unit]
    if not math.isfinite(result) or result <= 0:
        raise TitrationInputError(f"{label} is outside the supported numeric range.")
    return result


def _equivalence_data(analyte_m: float, analyte_ml: float, titrant_m: float,
                      analyte_factor: float, titrant_factor: float) -> dict:
    ca = _positive(analyte_m, "Analyte concentration")
    va = _positive(analyte_ml, "Analyte volume") * 1e-3
    ct = _positive(titrant_m, "Titrant concentration")
    na = _positive(analyte_factor, "Analyte equivalence factor")
    nt = _positive(titrant_factor, "Titrant equivalence factor")
    analyte_eq = ca * va * na
    veq_l = analyte_eq / (ct * nt)
    if not math.isfinite(veq_l) or veq_l <= 0:
        raise TitrationInputError("Calculated equivalence volume is outside the supported numeric range.")
    return {"analyte_molarity_mol_l": ca, "analyte_volume_l": va,
            "titrant_molarity_mol_l": ct, "analyte_factor": na,
            "titrant_factor": nt, "analyte_equivalents_mol": analyte_eq,
            "equivalence_volume_l": veq_l, "equivalence_volume_ml": veq_l * 1000.0}


def calculate_acid_base_titration(*, analyte_concentration: float, analyte_concentration_unit: str,
                                   analyte_volume: float, analyte_volume_unit: str,
                                   titrant_concentration: float, titrant_concentration_unit: str,
                                   analyte_equivalence_factor: float, titrant_equivalence_factor: float,
                                   titrant_added_volume: float | None = None,
                                   titrant_added_volume_unit: str = "mL") -> dict:
    ca = _concentration_m(analyte_concentration, analyte_concentration_unit, "Analyte concentration")
    ct = _concentration_m(titrant_concentration, titrant_concentration_unit, "Titrant concentration")
    va = _volume_l(analyte_volume, analyte_volume_unit, "Analyte volume")
    na = _positive(analyte_equivalence_factor, "Analyte equivalence factor")
    nt = _positive(titrant_equivalence_factor, "Titrant equivalence factor")
    eq = ca * va * na
    veq = eq / (ct * nt)
    if not math.isfinite(veq) or veq <= 0:
        raise TitrationInputError("Calculated equivalence volume is outside the supported numeric range.")
    result = {"equivalence_volume_ml": veq * 1000.0,
              "analyte_equivalents_mol": eq, "analyte_molarity_mol_l": ca,
              "titrant_molarity_mol_l": ct, "analyte_volume_l": va,
              "analyte_equivalence_factor": na, "titrant_equivalence_factor": nt,
              "calculation_steps": [
                  f"Convert analyte volume to {va:.12g} L and concentrations to mol/L.",
                  f"Analyte equivalents = C × V × n = {ca:.12g} × {va:.12g} × {na:.12g} = {eq:.12g} mol-eq.",
                  f"At equivalence, titrant equivalents equal analyte equivalents.",
                  f"V(eq) = equivalents / (C(titrant) × n(titrant)) = {veq*1000:.12g} mL.",
              ],
              "notes": [
                  "The equivalence point is the stoichiometric point; it is not necessarily the observed indicator endpoint.",
                  "Equivalence factors must match the balanced reaction and chosen proton/electron or charge-transfer definition.",
                  "This calculation does not predict pH at the endpoint or select an indicator.",
                  "Assumes a single quantitative reaction with known concentrations and no side reactions.",
              ]}
    if titrant_added_volume is not None:
        added_l = _volume_l(titrant_added_volume, titrant_added_volume_unit, "Titrant added volume")
        added_eq = ct * added_l * nt
        delta = added_eq - eq
        result["titrant_added_volume_ml"] = added_l * 1000.0
        result["added_titrant_equivalents_mol"] = added_eq
        result["equivalent_excess_mol"] = abs(delta)
        result["titration_state"] = "equivalence" if math.isclose(delta, 0.0, rel_tol=1e-9, abs_tol=1e-12) else ("titrant_excess" if delta > 0 else "analyte_excess")
        result["calculation_steps"].append(f"At the entered addition, titrant equivalents = {added_eq:.12g} mol-eq; signed difference (titrant − analyte) = {delta:.12g} mol-eq.")
    return result


def calculate_titration_molarity(*, amount: float, amount_unit: str, solution_volume: float, volume_unit: str) -> dict:
    amount_factors = {"mol": 1.0, "mmol": 1e-3, "umol": 1e-6}
    if amount_unit not in amount_factors:
        raise TitrationInputError("Amount unit must be mol, mmol, or umol.")
    n = _positive(amount, "Amount of solute") * amount_factors[amount_unit]
    v = _volume_l(solution_volume, volume_unit, "Solution volume")
    m = n / v
    return {"amount_mol": n, "solution_volume_l": v, "molarity_mol_l": m,
            "molarity_mmol_l": m * 1000.0,
            "calculation_steps": [f"Convert amount: {amount:.12g} {amount_unit} = {n:.12g} mol.",
                                  f"Convert solution volume: {solution_volume:.12g} {volume_unit} = {v:.12g} L.",
                                  f"M = n/V = {n:.12g}/{v:.12g} = {m:.12g} mol/L."],
            "notes": ["Use the final total solution volume, not the solvent volume.",
                      "This is a general molarity calculation; it does not by itself identify an unknown analyte concentration from titration data."]}


def calculate_titration_normality(*, molarity: float, molarity_unit: str, n_factor: float) -> dict:
    m = _concentration_m(molarity, molarity_unit, "Molarity")
    nf = _positive(n_factor, "n-factor")
    normality = m * nf
    return {"molarity_mol_l": m, "n_factor": nf, "normality_eq_l": normality,
            "normality_meq_l": normality * 1000.0,
            "calculation_steps": [f"Convert molarity to {m:.12g} mol/L.",
                                  f"Normality = molarity × n-factor = {m:.12g} × {nf:.12g} = {normality:.12g} eq/L."],
            "notes": ["The n-factor depends on the specific balanced reaction and equivalence definition; it must be supplied explicitly.",
                      "Do not infer n-factor from a formula alone."]}


def calculate_equivalent_weight(*, molar_mass: float | None = None, formula: str | None = None, n_factor: float) -> dict:
    nf = _positive(n_factor, "n-factor")
    if formula is not None:
        if molar_mass is not None:
            raise TitrationInputError("Supply either a chemical formula or a molar mass, not both.")
        mw_result = calculate_molecular_weight(formula)
        mw = mw_result.molar_mass_g_mol
        source = "shared ChemVerse molecular-weight engine"
    else:
        mw = _positive(molar_mass, "Molar mass")
        source = "user-supplied molar mass"
    ew = mw / nf
    return {"molar_mass_g_mol": mw, "n_factor": nf, "equivalent_weight_g_eq": ew,
            "calculation_steps": [f"Molar mass = {mw:.12g} g/mol ({source}).",
                                  f"Equivalent weight = molar mass / n-factor = {mw:.12g}/{nf:.12g} = {ew:.12g} g/eq."],
            "notes": ["Equivalent weight is reaction-dependent through the supplied n-factor.",
                      "For acid-base reactions, n-factor is the number of transferable H+ or OH− equivalents per formula unit for the specified reaction.",
                      "The formula pathway inherits the shared RDKit representative atomic-weight limitations."]}


def calculate_titration_endpoint_analysis(*, analyte_concentration: float, analyte_concentration_unit: str,
                                          analyte_volume: float, analyte_volume_unit: str,
                                          titrant_concentration: float, titrant_concentration_unit: str,
                                          analyte_equivalence_factor: float, titrant_equivalence_factor: float,
                                          endpoint_volume: float, endpoint_volume_unit: str) -> dict:
    ca = _concentration_m(analyte_concentration, analyte_concentration_unit, "Analyte concentration")
    ct = _concentration_m(titrant_concentration, titrant_concentration_unit, "Titrant concentration")
    va = _volume_l(analyte_volume, analyte_volume_unit, "Analyte volume")
    ve = _volume_l(endpoint_volume, endpoint_volume_unit, "Observed endpoint volume")
    na = _positive(analyte_equivalence_factor, "Analyte equivalence factor")
    nt = _positive(titrant_equivalence_factor, "Titrant equivalence factor")
    v_eq = ca * va * na / (ct * nt)
    absolute = (ve - v_eq) * 1000.0
    percent = (ve - v_eq) / v_eq * 100.0
    return {"equivalence_volume_ml": v_eq * 1000.0, "observed_endpoint_volume_ml": ve * 1000.0,
            "endpoint_bias_ml": absolute, "relative_endpoint_error_percent": percent,
            "absolute_relative_error_percent": abs(percent),
            "calculation_steps": [f"Calculate theoretical equivalence volume = {v_eq*1000:.12g} mL.",
                                  f"Endpoint bias = observed − equivalence = {ve*1000:.12g} − {v_eq*1000:.12g} = {absolute:.12g} mL.",
                                  f"Relative endpoint error = (observed − equivalence)/equivalence × 100 = {percent:.12g}%."],
            "notes": ["This compares an observed endpoint volume with a stoichiometric equivalence volume; it does not infer indicator color or an experimental pH jump.",
                      "Positive bias means titrant was added beyond the theoretical equivalence volume; negative bias means the observed endpoint occurred earlier.",
                      "Accuracy depends on the supplied concentrations, volumes, reaction stoichiometry, and endpoint measurement."]}


def calculate_unknown_titration_concentration(*, titrant_concentration: float, titrant_concentration_unit: str,
                                              titrant_volume: float, titrant_volume_unit: str,
                                              analyte_volume: float, analyte_volume_unit: str,
                                              analyte_equivalence_factor: float, titrant_equivalence_factor: float) -> dict:
    ct = _concentration_m(titrant_concentration, titrant_concentration_unit, "Titrant concentration")
    vt = _volume_l(titrant_volume, titrant_volume_unit, "Titrant volume at equivalence")
    va = _volume_l(analyte_volume, analyte_volume_unit, "Analyte aliquot volume")
    na = _positive(analyte_equivalence_factor, "Analyte equivalence factor")
    nt = _positive(titrant_equivalence_factor, "Titrant equivalence factor")
    unknown = ct * vt * nt / (va * na)
    return {"unknown_concentration_mol_l": unknown, "unknown_concentration_mmol_l": unknown * 1000.0,
            "titrant_amount_mol": ct * vt, "analyte_volume_l": va,
            "calculation_steps": [f"Convert titrant concentration and volumes to mol/L and L.",
                                  f"At equivalence: C(unknown) × V(analyte) × n(analyte) = C(titrant) × V(titrant) × n(titrant).",
                                  f"C(unknown) = ({ct:.12g} × {vt:.12g} × {nt:.12g}) / ({va:.12g} × {na:.12g}) = {unknown:.12g} mol/L."],
            "notes": ["The recorded titrant volume must correspond to the equivalence point, or a validated endpoint correction must be applied separately.",
                      "Equivalence factors must correspond to the balanced reaction.",
                      "Assumes a single quantitative reaction with no side reactions and correctly standardized titrant."]}


def _weak_acid_ph(total_acid_mol: float, sodium_mol: float, volume_l: float, ka: float) -> float:
    ct = total_acid_mol / volume_l
    na = sodium_mol / volume_l
    kw = 1e-14
    def charge_balance(log_h: float) -> float:
        h = 10.0 ** log_h
        a = ct * ka / (ka + h)
        return h + na - kw / h - a
    lo, hi = -16.0, 2.0
    flo, fhi = charge_balance(lo), charge_balance(hi)
    if flo > 0 or fhi < 0:
        raise TitrationInputError("Could not bracket the weak-acid equilibrium pH; check concentration and volume ranges.")
    for _ in range(180):
        mid = (lo + hi) / 2
        fm = charge_balance(mid)
        if fm > 0:
            hi = mid
        else:
            lo = mid
    return -((lo + hi) / 2)


def calculate_titration_curve(*, curve_type: Literal["strong_acid_strong_base", "weak_acid_strong_base"],
                              analyte_concentration: float, analyte_concentration_unit: str,
                              analyte_volume: float, analyte_volume_unit: str,
                              titrant_concentration: float, titrant_concentration_unit: str,
                              ka: float = 1.8e-5, points: int = 81) -> dict:
    ca = _concentration_m(analyte_concentration, analyte_concentration_unit, "Analyte concentration")
    cb = _concentration_m(titrant_concentration, titrant_concentration_unit, "Titrant concentration")
    va = _volume_l(analyte_volume, analyte_volume_unit, "Analyte volume")
    if curve_type not in ("strong_acid_strong_base", "weak_acid_strong_base"):
        raise TitrationInputError("Supported curve types are strong_acid_strong_base and weak_acid_strong_base.")
    if isinstance(points, bool) or not isinstance(points, int) or points < 21 or points > 301:
        raise TitrationInputError("Curve points must be an integer from 21 to 301.")
    k = _positive(ka, "Ka") if curve_type == "weak_acid_strong_base" else None
    veq = ca * va / cb
    if not math.isfinite(veq) or veq <= 0:
        raise TitrationInputError("Calculated equivalence volume is outside the supported numeric range.")
    data = []
    for i in range(points):
        fraction = 2.0 * i / (points - 1)
        vb = veq * fraction
        total_v = va + vb
        acid_mol = ca * va
        base_mol = cb * vb
        if curve_type == "strong_acid_strong_base":
            excess = (acid_mol - base_mol) / total_v
            h = (excess + math.sqrt(excess * excess + 4e-14)) / 2.0
            ph = -math.log10(h)
        else:
            ph = _weak_acid_ph(acid_mol, base_mol, total_v, k)
        data.append({"titrant_volume_ml": vb * 1000.0, "ph": ph})
    return {"curve_type": curve_type, "equivalence_volume_ml": veq * 1000.0,
            "points": data,
            "calculation_steps": [f"Initial analyte amount = C × V = {ca:.12g} × {va:.12g} = {acid_mol:.12g} mol.",
                                  f"Equivalence volume = n(analyte)/C(titrant) = {veq*1000:.12g} mL.",
                                  f"Calculated {points} pH points from 0 to twice the equivalence volume.",
                                  "Weak-acid curve solves the monoprotic acid charge balance at each addition; strong-acid curve uses strong-acid/strong-base stoichiometric excess and water autoionization."],
            "notes": ["Ideal aqueous model at 25 °C with Kw = 1.0 × 10⁻¹⁴; temperature dependence is not included.",
                      "Curve types supported: strong acid–strong base and monoprotic weak acid–strong base only.",
                      "Activities, activity coefficients, ionic strength, electrode response, indicator transition range, dilution non-ideality, and CO2 uptake are not modeled.",
                      "This is a theoretical curve, not experimental instrument data."]}
