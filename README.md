<div align="center">

<img src="resources/icons/furrow_icon.ico" alt="Irrigation water flowing between crop rows" width="88" height="88">

# FIDAT

**Furrow Irrigation Design and Assessment Tool**

[![Release v1.1.0](https://img.shields.io/badge/release-v1.1.0-087F75?logo=github&logoColor=white)](https://github.com/AmirrezaNemati/FIDAT/releases/tag/v1.1.0)
[![Python 3.12.3](https://img.shields.io/badge/Python-3.12.3-306998?logo=python&logoColor=FFD43B)](requirements.txt)
[![PyQt5](https://img.shields.io/badge/GUI-PyQt5-287A45?logo=qt&logoColor=white)](main_gui.py)
[![Windows x64](https://img.shields.io/badge/Windows-x64-1266AC)](#windows-installer)
[![License: GPL v3](https://img.shields.io/badge/license-GPLv3-6954A3)](LICENSE)

[![Download FIDAT v1.1.0 for Windows x64](https://img.shields.io/badge/Download_FIDAT-Windows_x64-00796B?style=for-the-badge&logo=github&logoColor=white)](https://github.com/AmirrezaNemati/FIDAT/releases/download/v1.1.0/FIDAT-Setup-1.1.0-x64.exe)

[Installation](#installation) · [Worked example](#worked-example) · [Citation](#citation) · [Contact](#contact)

</div>

FIDAT is an open-source desktop application for evaluating furrow irrigation and selecting a furrow length that maximizes application efficiency among feasible designs. It uses field measurements to estimate infiltration, plot advance and recession curves, and compare existing and optimized conditions.

## Installation

### Windows installer

1. Download [FIDAT-Setup-1.1.0-x64.exe](https://github.com/AmirrezaNemati/FIDAT/releases/download/v1.1.0/FIDAT-Setup-1.1.0-x64.exe) for 64-bit Windows.
2. Run the installer and follow the prompts. **No separate Python installation is required.**
3. Open **FIDAT** from the Start menu and try the [worked example](#worked-example).

### Run from source

Use this option to inspect or modify the code. The source application was tested on Windows 10 with Python 3.12.3 and PyQt5.

[![NumPy](https://img.shields.io/badge/NumPy-013243?logo=numpy&logoColor=white)](requirements.txt)
[![SciPy](https://img.shields.io/badge/SciPy-245B9E?logo=scipy&logoColor=white)](requirements.txt)
[![pandas](https://img.shields.io/badge/pandas-150458?logo=pandas&logoColor=white)](requirements.txt)
[![Matplotlib](https://img.shields.io/badge/Matplotlib-386B86)](requirements.txt)

**Windows setup**

1. Install 64-bit Python 3.12 with the `py` launcher. [Download the v1.1.0 source](https://github.com/AmirrezaNemati/FIDAT/archive/refs/tags/v1.1.0.zip) and extract it into a new folder.
2. Run `INSTALL_WINDOWS.bat` once while connected to the internet.
3. Double-click `RUN_FIDAT.bat` to open FIDAT.

The setup script uses Python 3.12 for new environments. It reuses an existing `.venv`. To check the version actually installed, run `.venv\Scripts\python.exe --version` from the project folder.

**Manual setup**

From the project folder, with a Python virtual environment activated, run:

```bash
python -m pip install -r requirements.txt
python main.py
```

## Worked example

Follow the five steps below to compare the existing furrow with alternative lengths using the [sample datasets](sample_data/).

### 1. Data

Click **Input data** and open [sample_data_1.TXT](sample_data/sample_data_1.TXT). Choose Kostiakov–Lewis, Kostiakov, Philip, or SCS. To reproduce the example, use the values shown below and click **Calculate**.

![Field measurements, infiltration models and search limits](resources/images/data-entry.webp)

### 2. Parameter estimation

Review the fitted coefficients, relative error (RE), and root mean square error (RMSE) for the selected model.

![Kostiakov–Lewis coefficients and model errors](resources/images/parameter-estimation.webp)

### 3. Existing Conditions

Compare measured and fitted advance and recession times. The gray dashed line assumes that field cutoff coincides with inlet recession. Check this assumption against your field records. The red line marks the calculated cutoff used for the depth profile. The green arrow shows the required opportunity time at the tail, not the observed duration.

![Advance and recession curves and infiltration depth along the existing furrow](resources/images/existing-conditions.webp)

### 4. Optimized Conditions

Compare application efficiency (AE), uniformity (CU), tailwater runoff (TWR), and deep percolation (DPR) across furrow lengths. In this example, the best feasible length is 150 m.

> [!WARNING]
> The yellow warning indicates that the model extrapolates beyond the measured data. Verify such estimates before applying them in the field.

![Performance curves and extrapolation warning for the selected design](resources/images/optimized-conditions.webp)

### 5. Optimization table

Select **Output data** to export the input parameters, field measurements, and feasible designs. Excel creates one workbook with three sheets. CSV creates three files; keep them together. Remove the header before reimporting exported field measurements. A value of `-1` marks missing data blocks.

![Feasible designs and water storage efficiency (WSE) with the 150 m row selected](resources/images/optimization-table.webp)

## Citation

For reproducibility, report the software version used in your analysis: [FIDAT v1.1.0](https://github.com/AmirrezaNemati/FIDAT/releases/tag/v1.1.0) · [Source code for this release](https://github.com/AmirrezaNemati/FIDAT/tree/v1.1.0).

If you use FIDAT in your research, please cite the associated manuscript:

> Nemati Mansour, A., Raoof, M., & Ostad-Ali-Askari, K. *Introduction and Validation of FIDAT Software for Irrigation Systems Analysis: A Case Study of Babolan Farm*. Submitted to **Agrosystems, Geosciences & Environment**.

## Contact

- **Developer:** [Amirreza Nemati Mansour](https://github.com/AmirrezaNemati) — [amirreza.nemati@ut.ac.ir](mailto:amirreza.nemati@ut.ac.ir)
- **Supervisor:** Dr. Majid Raoof — [majidraoof2000@gmail.com](mailto:majidraoof2000@gmail.com)
- **Corresponding Author (Manuscript):** Dr. Kaveh Ostad-Ali-Askari — [ostadaliaskari.k@of.iut.ac.ir](mailto:ostadaliaskari.k@of.iut.ac.ir)

## License

[GNU General Public License, version 3](LICENSE)
