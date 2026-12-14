# Spectroscopy Studio — Technical Specification

## Purpose
Spectroscopy Studio is a dedicated workspace for inspecting user-supplied experimental spectral data. It does not generate synthetic spectra and does not present algorithmic peak hints as confirmed chemical assignments.

## Supported input files
- CSV and delimited TXT files.
- Excel XLSX workbooks (first worksheet by default).
- Maximum upload size: 20 MiB per file.
- Maximum tabular rows: 100,000.
- At least two numeric columns are required. Users select x and y columns.
- Legacy binary XLS is not enabled in this build because the existing environment does not contain the required xlrd reader. It is not advertised in the file picker.

## Data integrity and storage
- Original upload bytes are saved under data/input/spectroscopy/ with a generated identifier and original extension.
- Original files are never overwritten by analysis.
- Analysis creates separate numeric arrays in memory and returns a processing log.
- Upload metadata reports the original filename, row count, numeric columns, and a preview.
- Invalid or missing x/y values are excluded from the analysis array and counted. The source file is unchanged.
- Uploaded files are listed in the workspace with an explicit active-file selection. Users can delete one file or delete all listed files after a browser confirmation. Deletion removes the stored original bytes by generated file ID; it does not delete unrelated files.

## Techniques
### C1 UV-Visible
- Plot wavelength against a user-selected absorbance or transmittance column.
- λmax is the x coordinate at the maximum processed y value.
- Local-maximum detection and peak labels are available.
- Optional linear endpoint baseline subtraction and centered moving-average smoothing.
- Multiple files can be overlaid for comparison.
- Beer–Lambert calibration uses ordinary least-squares fitting of A = m c + b, reports slope, intercept, R² and concentration from an unknown absorbance. Path length is recorded; molar absorptivity is reported only under the explicit assumption that concentration is mol/L and path length is cm.

### C2 FTIR
- Plot wavenumber against selected absorbance or transmittance data.
- For transmittance, local minima are treated as candidate absorption bands.
- Tentative local peak labels and approximate functional-group reference ranges are provided.
- The reference ranges are approximate aids, not identification rules.
- Comparison, baseline correction, smoothing and plot/data export are supported.

### C3 Raman
- Plot Raman shift against selected intensity data.
- Local-maximum peak suggestions, labels, comparison and export are supported.

### C4 Fluorescence
- Plot wavelength against selected intensity data.
- Excitation and emission datasets are uploaded as separate files and can be compared when their x/y units and acquisition conditions are compatible. Metadata-driven excitation/emission mode classification is not inferred.

### C5 NMR
- Plot chemical shift against selected intensity data.
- 1H and 13C spectra are uploaded as separate datasets. Axis values are retained in ppm; acquisition metadata and chemical assignments are not inferred.
- Peak suggestions and comparison are available. Peak-picking is not multiplet analysis or structure elucidation.

## Processing algorithms and audit trail
- Baseline correction: straight-line subtraction between the first and last valid signal values.
- Smoothing: centered moving average with an odd window from 3 to 101 points; no smoothing when window=1.
- Peak suggestions: local maxima (or minima in FTIR transmittance mode) using a user-supplied prominence threshold and a local five-point neighborhood on each side.
- Peak suggestions are tentative; the simple detector is not a substitute for validated instrument-specific peak-picking.
- Each analysis result lists selected columns, excluded invalid rows, baseline/smoothing actions, and peak threshold.
- Data downloads include original and processed signal columns in CSV form.

## Plot and export behavior
- SVG plot includes axis labels, units, plot title and tentative peak labels.
- Hovering peak markers exposes coordinates and prominence; a zoom control adjusts the visible horizontal plot region.
- SVG and PNG downloads are provided. PDF is available through the browser print-to-PDF workflow.
- Comparison plots use common x/y bounds for overlays. Confirm compatible units, sampling, preprocessing, normalization and acquisition conditions before interpreting.

## API
- POST /api/v1/spectroscopy/upload — multipart file upload and metadata/preview.
- DELETE /api/v1/spectroscopy/files/{file_id} — permanently delete one stored upload by its generated identifier.
- POST /api/v1/spectroscopy/analyze — selected file, technique, x/y columns and preprocessing options.
- POST /api/v1/spectroscopy/compare — backend comparison response for 2–8 files.
- POST /api/v1/spectroscopy/beer-lambert — calibration regression and unknown concentration.
- Original uploads are stored under data/input/spectroscopy/.

## Known limitations / future work
- XLS (legacy binary workbook) is not supported until xlrd is explicitly approved and installed.
- Text import currently relies on pandas delimiter inference; instrument-specific headers, multiple header rows, decimal commas, and multi-sheet selection need dedicated import controls.
- No automatic transmittance-percent to absorbance conversion is performed; the user selects the measured signal column and mode.
- Baseline correction is linear endpoint subtraction only; smoothing is moving-average only.
- Peak detection is intentionally simple and may miss shoulders, overlapping peaks, broad bands, low signal-to-noise peaks, or noisy local maxima.
- FTIR group ranges are approximate and do not account for all shifts or overlapping vibrations.
- No instrument metadata standardization, blank/reference correction, replicate statistics, quantitative uncertainty, or validated method transfer is implemented.
- Fluorescence excitation/emission scans are separate datasets; NMR 1H/13C are separate uploads.
- The current SVG viewer provides peak hover and a horizontal zoom slider; full trace crosshair, pan, arbitrary axis-range controls, and editable axis-unit metadata remain future UX work.
- PDF export invokes browser print-to-PDF rather than a server-generated report.
- Uploaded-file retention, deletion controls, authentication and cloud storage are not implemented; this is a local development workspace.
