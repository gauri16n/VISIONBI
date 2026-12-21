# VisionBI — Streamlit edition

VisionBI turns a spreadsheet into an interactive analytics workspace. This Streamlit implementation is original Python code and keeps the existing React/Vite application in the repository intact.

## Run on Windows

Open a terminal in this folder and run these commands one at a time:

```powershell
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

Open the local URL printed in the terminal (usually `http://localhost:8501`). Stop the app with **Ctrl+C** in that terminal.

## What it includes

- CSV, TSV, XLSX and XLS upload, plus a sample retail dataset
- Automatic cleanup of blank rows/columns, type detection, schema labeling, duplicate detection, and a data quality score
- KPI cards, monthly trends, top category comparisons, and grounded summary insights
- Data explorer with category and numeric filters, selectable columns, and CSV download
- Data quality view and exact duplicate removal
- Ask VisionBI for record counts, totals, averages, ranges, and common category values
- Markdown report export
- Optional Claude-generated findings. The request sends the detected schema and up to eight sample rows to Anthropic only after you click **Generate AI insights**. The key is read from `ANTHROPIC_API_KEY`, Streamlit secrets, or the existing React `.env` entry.

## Dependencies

Python 3.10 or newer is recommended. Install the packages from `requirements.txt` before launching. The existing React application and its `.env` are separate; don't commit `.env` or share its API key.
