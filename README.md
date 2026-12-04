# RSM Generator

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.24685972.svg)]
(https://doi.org/ 10.5281/zenodo.24685972)

Free and open-source application for visualizing **Response Surface Methodology (RSM)** models.

Enter the model equation, adjust the variables using sliders, and visualize the results as a 3D graph, a 2D contour plot, or an interactive 3D surface. You can also compare the model with experimental data points (CSV or Excel files).

Works **100% offline**, with no API keys or user accounts required.

## Installation (Windows)

1. Go to the [Releases](../../releases) page and download `RSM_Setup.exe`.
2. Run the installer. Python and administrator privileges are not required.
3. Launch **RSM Generator** using the desktop shortcut. Your browser will open automatically.
4. To close the application, simply close the browser tab or click **Exit Program** in the sidebar menu.

> **Windows warning:** Since the installer does not have a paid digital signature, Windows SmartScreen may display the message "Windows protected your PC". Click **More info → Run anyway**.

## How to Use

- **Equation Tab:** Enter the model equation (e.g., `a + b*X + c*Y + d*X*Y`). Every variable other than X and Y automatically becomes an adjustable slider.
- **Data Tab:** Load a `.csv` file (comma-, semicolon-, or tab-separated) or an `.xlsx` file containing your experimental data points.
- **Plot Tab:** Customize axis labels and ranges, real-scale values, colors, and plot styles. You can also export figures as PNG files (300 dpi).

## Running from Source Code

```bash
pip install -r requirements.txt
streamlit run app_rsm.py
```

Requires Python 3.11 or 3.12.

## Building the Installer (For Developers)

1. Install [Python 3.12](https://www.python.org/downloads/) and [Inno Setup 6](https://jrsoftware.org/isinfo.php).
2. Double-click `build_windows.bat` (generates `dist\RSM\RSM.exe`).

   Use `build_windows.bat debug` to keep a terminal window open and display error messages.

3. Open `installer.iss` in Inno Setup and click **Compile** (generates `installer\RSM_Setup.exe`).
4. If the application fails to launch, check the log file at `%LOCALAPPDATA%\GeradorRSM\rsm.log`.

## Credits and Citation

Created by **Francisquini** ([ORCID](https://orcid.org/0009-0009-4316-5036) · [Lattes CV](https://busca-cv-lattes.cnpq.br/curriculo/8499246408465393)) and **Oliveira** ([ORCID](https://orcid.org/0000-0001-8355-3716) · [Lattes CV](https://busca-cv-lattes.cnpq.br/curriculo/9575861118583449)), with assistance from **Claude**, the AI assistant developed by [Anthropic](https://www.anthropic.com).

If this software contributes to your work, please cite it as follows:

> Francisquini & Oliveira. RSM Generator: Response Surface Visualization [software]. 2026.  
> Zenodo. https://doi.org/10.5281/zenodo.24685973. Developed with assistance from Claude (Anthropic).

GitHub also provides a citation through the **Cite this repository** button (`CITATION.cff` file).

## License

The source code is distributed under the [MIT License](LICENSE).

The application uses the following open
