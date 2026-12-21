# Windows Installation & Execution Guide (PowerShell)

**Developed by Mohammad Tashfeen**

Primary target: **Windows 10/11 with Python 3.12 (`py -3.12`)**. All core features run locally offline after installing dependencies.

## 1. Check Python Version
```powershell
py -3.12 --version
```

## 2. Optional Virtual Environment
```powershell
cd Poll-Results-Visualizer
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
```

## 3. Install Dependencies
```powershell
py -3.12 -m pip install --upgrade pip
py -3.12 -m pip install -r requirements.txt
```

## 4. Generate Synthetic Data, Clean, Charts & Reports
```powershell
py -3.12 scripts\run_pipeline.py
```

## 5. Launch the Interactive Streamlit Dashboard
```powershell
py -3.12 -m streamlit run app\main.py
```
Or simply double-click **`run_project.bat`**.

## 6. Run Automated Pytest Suite
```powershell
py -3.12 -m pytest tests\ -v
```

## 7. Rebuild PowerPoint Presentation
```powershell
py -3.12 scripts\generate_presentation.py
```

## 8. Optional: Automated Playwright Screenshot Capture
```powershell
py -3.12 -m pip install playwright
py -3.12 -m playwright install chromium
# In Terminal 1: py -3.12 -m streamlit run app\main.py --server.headless true
# In Terminal 2: py -3.12 scripts\capture_screenshots.py
```

## macOS / Linux Equivalent
Replace `py -3.12` with `python3` and backslashes `\` with forward slashes `/`.
