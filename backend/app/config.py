"""
Configuration for the application
"""

from pathlib import Path

# Base directory
BASE_DIR = Path(__file__).parent.parent

# Data directory
DATA_DIR = BASE_DIR / 'data'
DATA_DIR.mkdir(exist_ok=True)

# File paths
HISTORICAL_DATA_FILE = DATA_DIR / 'indian_it_sector_historical_data.csv'

# Indian IT Companies
INDIAN_IT_STOCKS = {
    'WIPRO.NS': {
        'name': 'Wipro Limited',
        'sector': 'IT Services',
        'exchange': 'NSE',
        'currency': 'INR'
    },
    'INFY.NS': {
        'name': 'Infosys Limited',
        'sector': 'IT Services',
        'exchange': 'NSE',
        'currency': 'INR'
    },
    'TECHM.NS': {
        'name': 'Tech Mahindra Limited',
        'sector': 'IT Services',
        'exchange': 'NSE',
        'currency': 'INR'
    },
    'TCS.NS': {
        'name': 'Tata Consultancy Services',
        'sector': 'IT Services',
        'exchange': 'NSE',
        'currency': 'INR'
    },
    'HCLTECH.NS': {
        'name': 'HCL Technologies Limited',
        'sector': 'IT Services',
        'exchange': 'NSE',
        'currency': 'INR'
    }
}

# Get list of symbols
SYMBOLS = list(INDIAN_IT_STOCKS.keys())

# Timezone
TIMEZONE = 'Asia/Kolkata'