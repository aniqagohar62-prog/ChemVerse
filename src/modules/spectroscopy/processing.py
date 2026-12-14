"""Spectroscopy data ingestion and transparent processing utilities.

Original uploaded files are retained byte-for-byte under data/input/spectroscopy.
Processed arrays are returned separately and never overwrite source files.
"""
from __future__ import annotations

import io
import os
import uuid
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

MAX_UPLOAD_BYTES = 20 * 1024 * 1024
MAX_ROWS = 100_000
ALLOWED_EXTENSIONS = {".csv", ".txt", ".xlsx"}
DATA_DIR = (
    Path(os.getenv("TMPDIR", "/tmp")) / "chemverse" / "spectroscopy"
    if os.getenv("VERCEL") == "1"
    else Path(__file__).resolve().parents[3] / "data" / "input" / "spectroscopy"
)

FTIR_RANGES = [
    {"group":"Oâ€“H (alcohol/phenol)","min":3200,"max":3600,"note":"Broad band; hydrogen bonding affects position."},
    {"group":"Oâ€“H (carboxylic acid)","min":2500,"max":3300,"note":"Very broad characteristic envelope."},
    {"group":"Nâ€“H","min":3300,"max":3500,"note":"One or two bands depending on amine class."},
    {"group":"â‰¡Câ€“H","min":3260,"max":3330,"note":"Sharp terminal alkyne Câ€“H stretch."},
    {"group":"Câ€“H (spÂ³)","min":2850,"max":2960,"note":"Aliphatic Câ€“H stretching region."},
    {"group":"Câ€“H (spÂ²)","min":3000,"max":3100,"note":"Alkene/aromatic Câ€“H stretching region."},
    {"group":"Câ‰¡N","min":2210,"max":2260,"note":"Nitrile stretching region."},
    {"group":"Câ‰¡C","min":2100,"max":2260,"note":"Often weak; may be absent for symmetrical alkynes."},
    {"group":"C=O","min":1650,"max":1800,"note":"Position depends strongly on functional-group environment."},
    {"group":"C=C (aromatic/alkene)","min":1450,"max":1680,"note":"Overlapping modes are common."},
    {"group":"Câ€“O","min":1000,"max":1300,"note":"Alcohol, ether, ester and related vibrations."},
    {"group":"Câ€“N","min":1020,"max":1350,"note":"Amine/amide region; overlaps with other modes."},
]

def _read_frame(filename: str, content: bytes) -> pd.DataFrame:
    ext = Path(filename).suffix.lower()
    if ext not in ALLOWED_EXTENSIONS:
        raise ValueError("Supported file types are CSV, TXT, XLSX, and XLS.")
    if not content:
        raise ValueError("The uploaded file is empty.")
    if len(content) > MAX_UPLOAD_BYTES:
        raise ValueError("The file exceeds the 20 MB upload limit.")
    try:
        if ext in {".xlsx", ".xls"}:
            frame = pd.read_excel(io.BytesIO(content))
        else:
            frame = pd.read_csv(io.BytesIO(content), sep=None, engine="python", comment="#")
    except Exception as exc:
        raise ValueError(f"Could not read the uploaded data file: {exc}") from exc
    if frame.empty:
        raise ValueError("No tabular data rows were found in the uploaded file.")
    if len(frame) > MAX_ROWS:
        raise ValueError(f"The file contains more than the {MAX_ROWS:,}-row processing limit.")
    frame.columns = [str(c).strip() for c in frame.columns]
    if len(set(frame.columns)) != len(frame.columns):
        raise ValueError("Column names must be unique.")
    numeric = frame.apply(pd.to_numeric, errors="coerce")
    numeric_columns = [str(c) for c in numeric.columns if numeric[c].notna().sum() >= 2]
    if len(numeric_columns) < 2:
        raise ValueError("At least two columns with numeric spectral data are required.")
    return frame

def save_upload(filename: str, content: bytes) -> dict[str, Any]:
    frame = _read_frame(filename, content)
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    file_id = uuid.uuid4().hex
    safe_suffix = Path(filename).suffix.lower()
    stored = DATA_DIR / f"{file_id}{safe_suffix}"
    stored.write_bytes(content)
    numeric = frame.apply(pd.to_numeric, errors="coerce")
    numeric_cols = [str(c) for c in numeric.columns if numeric[c].notna().sum() >= 2]
    preview = frame.head(8).replace({np.nan: None}).to_dict(orient="records")
    return {
        "file_id": file_id, "original_filename": Path(filename).name,
        "stored_filename": stored.name, "row_count": int(len(frame)),
        "columns": [{"name":str(c),"numeric":bool(c in numeric_cols)} for c in frame.columns],
        "numeric_columns": numeric_cols, "preview": preview,
        "original_preserved": True,
    }

def delete_upload(file_id: str) -> dict[str, Any]:
    """Delete exactly one previously uploaded source file by its generated ID."""
    if not file_id.isalnum() or len(file_id) != 32:
        raise ValueError("Invalid uploaded-file identifier.")
    matches = list(DATA_DIR.glob(file_id + ".*"))
    if not matches:
        raise ValueError("Uploaded source file was not found; it may already have been deleted.")
    if len(matches) != 1 or matches[0].parent.resolve() != DATA_DIR.resolve():
        raise ValueError("The uploaded-file record is ambiguous; no file was deleted.")
    path = matches[0]
    original_name = path.name
    path.unlink()
    return {"file_id": file_id, "deleted": True, "stored_filename": original_name}


def _load_stored(file_id: str) -> tuple[pd.DataFrame, str]:
    if not file_id.isalnum() or len(file_id) != 32:
        raise ValueError("Invalid uploaded-file identifier.")
    matches = list(DATA_DIR.glob(file_id + ".*"))
    if len(matches) != 1:
        raise ValueError("Uploaded source file was not found. Please upload it again.")
    path = matches[0]
    frame = _read_frame(path.name, path.read_bytes())
    return frame, path.name

def analyze_spectrum(
    file_id: str, technique: str, x_column: str, y_column: str,
    signal_mode: str = "absorbance", baseline_correction: bool = False,
    smoothing_window: int = 1, peak_prominence: float = 0.0,
    title: str = "",
) -> dict[str, Any]:
    frame, stored_name = _load_stored(file_id)
    if technique not in {"uv_vis","ftir","raman","fluorescence","nmr"}:
        raise ValueError("Select a supported spectroscopy technique.")
    if x_column not in frame.columns or y_column not in frame.columns:
        raise ValueError("Selected x/y columns do not exist in the uploaded file.")
    x = pd.to_numeric(frame[x_column], errors="coerce").to_numpy(dtype=float)
    y = pd.to_numeric(frame[y_column], errors="coerce").to_numpy(dtype=float)
    valid = np.isfinite(x) & np.isfinite(y)
    removed = int(len(x) - valid.sum())
    x, original_y = x[valid], y[valid]
    if len(x) < 3:
        raise ValueError("At least three valid numeric x/y data pairs are required.")
    order = np.argsort(x)
    x, original_y = x[order], original_y[order]
    y = original_y.copy()
    operations = [f"Selected x column '{x_column}' and y column '{y_column}'."]
    if removed:
        operations.append(f"Excluded {removed} rows with non-numeric or missing x/y values; original file unchanged.")
    if baseline_correction:
        baseline = np.linspace(y[0], y[-1], len(y))
        y = y - baseline
        operations.append("Applied linear endpoint baseline subtraction (straight line between first and last valid points).")
    if smoothing_window > 1:
        if smoothing_window < 3 or smoothing_window % 2 == 0 or smoothing_window > min(101, len(y) // 2 * 2 + 1):
            raise ValueError("Smoothing window must be an odd integer from 3 to 101 and smaller than the data length.")
        half = smoothing_window // 2
        padded = np.pad(y, (half, half), mode="edge")
        y = np.convolve(padded, np.ones(smoothing_window) / smoothing_window, mode="valid")
        operations.append(f"Applied centered moving-average smoothing with window {smoothing_window} points.")
    else:
        operations.append("No smoothing applied.")
    mode = signal_mode.lower()
    if technique == "ftir" and mode not in {"absorbance","transmittance"}:
        raise ValueError("FTIR signal mode must be absorbance or transmittance.")
    search = -y if technique == "ftir" and mode == "transmittance" else y
    peaks = []
    threshold = float(peak_prominence)
    for i in range(1, len(search)-1):
        if search[i] > search[i-1] and search[i] >= search[i+1]:
            local_prom = search[i] - max(min(search[max(0,i-5):i+1]), min(search[i:min(len(search),i+6)]))
            if local_prom >= threshold:
                peaks.append({"x":float(x[i]),"y":float(y[i]),"prominence":float(local_prom),"label":f"Peak {len(peaks)+1}"})
    peaks.sort(key=lambda p:p["prominence"], reverse=True)
    peaks = peaks[:100]
    peaks.sort(key=lambda p:p["x"])
    operations.append(f"Detected {len(peaks)} tentative local maxima using prominence threshold {threshold:g}; confirm assignments manually.")
    lambda_max = None
    if technique == "uv_vis":
        imax = int(np.argmax(y))
        lambda_max = {"wavelength":float(x[imax]),"signal":float(y[imax])}
        operations.append("Reported lambda-max as the wavelength of the maximum processed signal in the selected y column.")
    groups = []
    if technique == "ftir":
        for peak in peaks:
            matches = [r for r in FTIR_RANGES if r["min"] <= peak["x"] <= r["max"]]
            if matches:
                groups.append({"peak_x":peak["x"],"tentative_matches":[r["group"] for r in matches]})
        operations.append("Functional-group ranges are approximate reference aids, not definitive identifications.")
    plot_x = x[::-1] if technique == "nmr" else x
    plot_y = y[::-1] if technique == "nmr" else y
    return {
        "file_id":file_id,"source_filename":stored_name,"technique":technique,
        "title":title or f"{technique.replace('_',' ').upper()} spectrum",
        "x_label":{"uv_vis":"Wavelength (nm)","ftir":"Wavenumber (cmâ»Â¹)","raman":"Raman shift (cmâ»Â¹)","fluorescence":"Wavelength (nm)","nmr":"Chemical shift (ppm)"}[technique],
        "y_label":"Transmittance (selected units)" if technique=="ftir" and mode=="transmittance" else ("Absorbance (selected units)" if technique in {"uv_vis","ftir"} else "Intensity (selected units)"),
        "x":plot_x.tolist(),"y":plot_y.tolist(),"original_x":x.tolist(),"original_y":original_y.tolist(),
        "processed_y":y.tolist(),"peaks":peaks,"lambda_max":lambda_max,
        "ftir_assignments":groups,"functional_group_reference_ranges":FTIR_RANGES if technique=="ftir" else [],
        "processing_log":operations,"row_count":int(len(x)),"excluded_rows":removed,
        "original_preserved":True,"axis_reversed":technique=="nmr",
        "scientific_note":"Peak suggestions are algorithmic and tentative. Functional-group ranges are approximate; spectral interpretation requires chemical context and user confirmation.",
    }

def beer_lambert_calibration(concentrations: list[float], absorbances: list[float], unknown_absorbance: float, path_length_cm: float = 1.0) -> dict[str, Any]:
    if len(concentrations) != len(absorbances) or len(concentrations) < 2:
        raise ValueError("Provide at least two paired calibration concentrations and absorbances.")
    c = np.asarray(concentrations,dtype=float); a = np.asarray(absorbances,dtype=float)
    if not np.all(np.isfinite(c)) or not np.all(np.isfinite(a)) or not np.isfinite(unknown_absorbance) or not np.isfinite(path_length_cm):
        raise ValueError("Calibration values must be finite numbers.")
    if np.any(c < 0) or path_length_cm <= 0:
        raise ValueError("Concentrations must be non-negative and path length must be positive.")
    slope, intercept = np.polyfit(c,a,1)
    predicted = slope*c + intercept
    ss_res = float(np.sum((a-predicted)**2)); ss_tot = float(np.sum((a-np.mean(a))**2))
    r2 = 1.0 - ss_res/ss_tot if ss_tot else 1.0
    if slope <= 0:
        raise ValueError("Calibration slope must be positive to calculate an unknown concentration.")
    concentration = (unknown_absorbance-intercept)/slope
    return {"slope_absorbance_per_concentration":float(slope),"intercept":float(intercept),"r_squared":r2,
            "unknown_absorbance":float(unknown_absorbance),"unknown_concentration":float(concentration),
            "path_length_cm":float(path_length_cm),"molar_absorptivity_if_concentration_is_mol_l":float(slope/path_length_cm),
            "calibration_points":len(c),"calculation_steps":["Fit ordinary least-squares line A = m c + b to the supplied standards.","Calculate unknown concentration as (A_unknown - b) / m."],
            "notes":["Concentrations must use one consistent unit. Molar absorptivity is only meaningful when concentration is mol/L and path length is cm.","Inspect residuals and calibration range; do not extrapolate without justification.","The fitted intercept is retained rather than forced through zero."]}

