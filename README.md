# Stock Predictor: Daily Data Automation & Insights for Indian IT Stocks
### Overview
Stock Predictor automates the process of fetching, updating, and analyzing stock data for leading Indian IT sector companies from Yahoo Finance, generating actionable insights using advanced technical indicators suitable for ML model preparation. The repository includes automation scripts for scheduling daily updates, validation routines, and modular utilities for quick dataset inspection and symbol analysis.​

### Features
Fetches and updates daily stock price data for top Indian IT companies (e.g., TCS, Infosys, Wipro, HCL Tech, Tech Mahindra).​

Computes technical indicators: Moving Averages, EMA, MACD, RSI, Bollinger Bands, Volatility, Daily Returns, ATR, etc..​

Automated scheduling for daily updates (at 4 PM IST) using background scheduler, no external task scheduler required.​

Insight generation includes trend detection (uptrend/downtrend/sideways), RSI signaling, volatility, and volume signals.​

Data validation and CSV structure checks for machine learning readiness.​

Utility scripts for symbol mapping, quick analysis, and verifying last updates.​

Modular and extensible—easy to add new companies or indicators.

## Project Structure
File/Dir	Purpose
update_daily_data.py	Fetches latest daily stock data & computes indicators​
yfinance_fetch.py	Initial historical data download (Yahoo Finance)​
generate_daily_insights.py	Generates statistical and ML-ready insights​
auto_scheduler.py	Automates daily update schedule (4 PM IST)​
check_csv.py	Checks validity and required columns in CSV​
verify_update.py	Verifies update status, reports dataset health​
analyze_symbols.py	Symbol mapping and analysis utilities​
requirements.txt	Python dependencies​
start_all_services.bat / stop_scheduler.bat	Windows batch files for automation control
Installation
Clone the repository:


git clone https://github.com/yourusername/stock_predictor.git
cd stock_predictor
Install dependencies:


pip install -r requirements.txt
(Optional) For NodeJS utilities or React frontend, use:


npm install
(Refer to package.json if frontend or visualizations exist.)

Usage
Initialize Data:
Run yfinance_fetch.py once to create the initial data/indianitsectorhistoricaldata.csv file.

Daily Update:
Run update_daily_data.py or start the scheduler using auto_scheduler.py for automated updates.

Generate Insights:
Run generate_daily_insights.py after daily data update.

Utilities:

verify_update.py: Checks latest data status.

check_csv.py: Validates CSV structure.

analyze_symbols.py: Lists unique symbols, date ranges, mapping.

Start/Stop Automation:

Use start_all_services.bat and stop_scheduler.bat for Windows automation.

Technical Indicators Computed
MA5, MA10, MA20, MA50 (Simple Moving Averages)

EMA12, EMA26 (Exponential Moving Averages)

MACD, Signal Line

Bollinger Bands (Upper, Middle, Lower)

Volatility (20-day Std)

Daily Return (pct change)

RSI (Relative Strength Index)

ATR (Average True Range)​

Supported Companies
TCS (Tata Consultancy Services)

INFY (Infosys)

WIPRO

HCLTECH (HCL Tech)

TECHM (Tech Mahindra)​

Automation
Scheduler (auto_scheduler.py) runs updates daily at 4 PM IST using the schedule module, logs events, and offers manual triggering and graceful shutdown.​

Batch scripts for easy start and stop on Windows.

### Data Files
data/indianitsectorhistoricaldata.csv: Main dataset (auto-generated/updated)

data/backup/: Periodic data backups

logs/: Contains all update and automation logs

## Contribution Guidelines
Fork the repo, create a feature branch, submit a PR.

Update/add indicators or company symbols in Python dict as required.

Follow PEP8, modularize new features/utilities.

License
MIT License (Suggested, specify in repo)

Other Essential Files and Suggestions
LICENSE
Add a license file (MIT or Apache 2.0 for open source).

.gitignore
Ignore typical Python, CSV, log, and backup folders.

CONTRIBUTING.md
Guidelines for issue submission, PR reviews, code formatting, branch naming.

docs/
Folder for API docs, design papers, notebooks (optional).
