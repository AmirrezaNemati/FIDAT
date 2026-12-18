# FIDAT — Furrow Irrigation Design and Assessment Tool

[![License: GPL v3](https://img.shields.io/badge/license-GPLv3-blue.svg)](LICENSE)

FIDAT is an open-source desktop application for evaluating furrow irrigation and selecting a furrow length that maximizes application efficiency among feasible designs. It uses field measurements to estimate infiltration, plot advance and recession curves, and compare existing and optimized conditions.

**Development environment:** The developer reports that FIDAT was developed and tested with Python 3.15. The interface uses PyQt5.

## Installation

### Windows

1. Install standard 64-bit Python with the `py` launcher. Download and extract the repository into a new folder.
2. Run `INSTALL_WINDOWS.bat` once while connected to the internet.
3. Double-click `RUN_FIDAT.bat` to open FIDAT.

The installer looks for Python 3.15 first, then 3.14 through 3.11. It reuses an existing `.venv`. To check the version actually installed, run `.venv\Scripts\python.exe --version` from the project folder.

### Manual setup

From the project folder, with a Python virtual environment activated, run:

```bash
python -m pip install -r requirements.txt
python main.py
```

## Try the sample data

### 1. Data

Click **Input data** and open [sample_data_1.TXT](sample_data/sample_data_1.TXT). Choose Kostiakov–Lewis, Kostiakov, Philip, or SCS. To reproduce the example, use the values shown below and click **Calculate**.

![Field measurements, infiltration models and search limits](resources/images/data-entry.webp)

### 2. Parameters Estimation

Review the fitted coefficients, relative error (RE), and root mean square error (RMSE) for the selected model.

![Kostiakov–Lewis coefficients and model errors](resources/images/parameter-estimation.webp)

### 3. Existing Conditions

Compare measured and fitted advance and recession times. The gray dashed line assumes that field cutoff coincides with inlet recession. Check this assumption against your field records. The red line marks the calculated cutoff used for the depth profile. The green arrow shows the required opportunity time at the tail, not the observed duration.

![Advance and recession curves and infiltration depth along the existing furrow](resources/images/existing-conditions.webp)

### 4. Optimized Conditions

Compare application efficiency (AE), uniformity (CU), tailwater runoff (TWR), and deep percolation (DPR) across furrow lengths. In this example, the best feasible length is 150 m. The yellow warning indicates that the model extrapolates beyond the measured data. Verify such estimates before applying them in the field.

![Performance curves and extrapolation warning for the selected design](resources/images/optimized-conditions.webp)

### 5. Optimization table

Select **Output data** to export the input parameters, field measurements, and feasible designs. Excel creates one workbook with three sheets. CSV creates three files; keep them together. Remove the header before reimporting exported field measurements. A value of `-1` marks missing data blocks.

![Feasible designs and water storage efficiency (WSE) with the 150 m row selected](resources/images/optimization-table.webp)

## Citation

If you use FIDAT in your research, please cite the associated manuscript:

> Nemati Mansour, A., Raoof, M., & Ostad-Ali-Askari, K. *Introduction and Validation of FIDAT Software for Irrigation Systems Analysis: A Case Study of Babolan Farm*. Submitted to **Agrosystems, Geosciences & Environment**.

## Contact

- **Developer:** [Amirreza Nemati Mansour](https://github.com/AmirrezaNemati) — [amirreza.nemati@ut.ac.ir](mailto:amirreza.nemati@ut.ac.ir)
- **Supervisor:** Dr. Majid Raoof — [majidraoof2000@gmail.com](mailto:majidraoof2000@gmail.com)
- **Corresponding Author (Manuscript):** Dr. Kaveh Ostad-Ali-Askari — [ostadaliaskari.k@of.iut.ac.ir](mailto:ostadaliaskari.k@of.iut.ac.ir)

## License

[GNU General Public License, version 3](LICENSE)
