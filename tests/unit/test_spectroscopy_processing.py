import io
import pandas as pd
import pytest

from src.modules.spectroscopy import processing


def csv_bytes():
    return b"wavelength_nm,absorbance\n400,0.1\n450,0.3\n500,0.8\n550,0.4\n600,0.2\n"


def test_upload_preserves_original_and_returns_numeric_columns(tmp_path, monkeypatch):
    monkeypatch.setattr(processing, "DATA_DIR", tmp_path)
    result = processing.save_upload("sample.csv", csv_bytes())
    assert result["original_preserved"] is True
    assert result["numeric_columns"] == ["wavelength_nm", "absorbance"]
    assert (tmp_path / result["stored_filename"]).read_bytes() == csv_bytes()


def test_uv_vis_lambda_max_and_peak_detection(tmp_path, monkeypatch):
    monkeypatch.setattr(processing, "DATA_DIR", tmp_path)
    upload = processing.save_upload("sample.csv", csv_bytes())
    result = processing.analyze_spectrum(upload["file_id"], "uv_vis", "wavelength_nm", "absorbance")
    assert result["lambda_max"]["wavelength"] == 500
    assert any(peak["x"] == 500 for peak in result["peaks"])
    assert result["original_preserved"] is True


def test_processing_does_not_change_source_data(tmp_path, monkeypatch):
    monkeypatch.setattr(processing, "DATA_DIR", tmp_path)
    raw = csv_bytes()
    upload = processing.save_upload("sample.csv", raw)
    processing.analyze_spectrum(upload["file_id"], "uv_vis", "wavelength_nm", "absorbance", baseline_correction=True, smoothing_window=3)
    assert (tmp_path / upload["stored_filename"]).read_bytes() == raw


def test_rejects_unsupported_and_empty_files():
    with pytest.raises(ValueError, match="Supported file types"):
        processing.save_upload("spectrum.pdf", b"not csv")
    with pytest.raises(ValueError, match="empty"):
        processing.save_upload("empty.csv", b"")


def test_beer_lambert_known_linear_calibration():
    result = processing.beer_lambert_calibration([0,1,2,3],[0.1,0.3,0.5,0.7],0.5,1.0)
    assert result["slope_absorbance_per_concentration"] == pytest.approx(0.2)
    assert result["intercept"] == pytest.approx(0.1)
    assert result["unknown_concentration"] == pytest.approx(2.0)
    assert result["r_squared"] == pytest.approx(1.0)


def test_invalid_calibration_lengths_rejected():
    with pytest.raises(ValueError, match="paired"):
        processing.beer_lambert_calibration([1],[0.2],0.3)

def test_xlsx_upload_is_supported(tmp_path, monkeypatch):
    monkeypatch.setattr(processing, "DATA_DIR", tmp_path)
    buffer = io.BytesIO()
    pd.DataFrame({"wavenumber_cm-1":[400,500,600],"intensity":[0.2,0.8,0.3]}).to_excel(buffer, index=False)
    result = processing.save_upload("ftir.xlsx", buffer.getvalue())
    assert result["numeric_columns"] == ["wavenumber_cm-1", "intensity"]
    assert (tmp_path / result["stored_filename"]).exists()


def test_txt_delimited_upload_is_supported(tmp_path, monkeypatch):
    monkeypatch.setattr(processing, "DATA_DIR", tmp_path)
    result = processing.save_upload("raman.txt", b"shift intensity\n100 12\n200 30\n300 15\n")
    assert result["numeric_columns"] == ["shift", "intensity"]
    assert result["row_count"] == 3


def test_delete_upload_removes_only_requested_file(tmp_path, monkeypatch):
    monkeypatch.setattr(processing, "DATA_DIR", tmp_path)
    first = processing.save_upload("first.csv", csv_bytes())
    second = processing.save_upload("second.csv", csv_bytes())
    result = processing.delete_upload(first["file_id"])
    assert result["deleted"] is True
    assert not (tmp_path / first["stored_filename"]).exists()
    assert (tmp_path / second["stored_filename"]).exists()


def test_delete_upload_rejects_invalid_or_missing_id(tmp_path, monkeypatch):
    monkeypatch.setattr(processing, "DATA_DIR", tmp_path)
    with pytest.raises(ValueError, match="Invalid"):
        processing.delete_upload("../bad")
    with pytest.raises(ValueError, match="not found"):
        processing.delete_upload("a" * 32)
