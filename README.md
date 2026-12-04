# Personal Finance Tracker

A simple web app for tracking income and expenses, built with Python and Streamlit. Add transactions, remove them with one click and see where your money goes through interactive charts.

![Python](https://img.shields.io/badge/Python-3776AB?style=flat-square&logo=python&logoColor=white)
![Streamlit](https://img.shields.io/badge/Streamlit-FF4B4B?style=flat-square&logo=streamlit&logoColor=white)
![Plotly](https://img.shields.io/badge/Plotly-3F4F75?style=flat-square&logo=plotly&logoColor=white)

![App screenshot](FinanceTracker.png)

## Features

- Add income and expenses with amount, category and date
- Delete entries easily from the list
- Spending by category chart
- Balance over time chart
- Interactive Plotly charts with hover details

## Tech stack

| Part | Technology |
|------|------------|
| Language | Python |
| UI | Streamlit |
| Charts | Plotly |

## Getting started

**Requirements:** Python 3.9 or newer

1. Clone the repository

   ```bash
   git clone https://github.com/Dizmaures/personal-finance-tracker.git
   cd personal-finance-tracker
   ```

2. Install dependencies

   ```bash
   pip install -r requirements.txt
   ```

3. Run the app

   ```bash
   streamlit run app.py
   ```

   The app opens in your browser at `http://localhost:8501`.

**Windows PowerShell:** if `pip` or `streamlit` is not recognised, use the module form:

```powershell
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

## Project structure

```
personal-finance-tracker/
├── app.py             # Streamlit app
├── requirements.txt   # Python dependencies
└── README.md
```

## Roadmap

- [ ] Deploy to Streamlit Community Cloud
- [ ] Monthly budget limits per category
- [ ] Export transactions to CSV

## Author

**Kristaps** - [GitHub](https://github.com/Dizmaures) · [LinkedIn](https://www.linkedin.com/in/kristapsxzarins/)
