"""
Continuous scheduler - Runs in background and executes updates at 4 PM IST daily
No Task Scheduler needed - Just keep this script running
"""

import schedule
import time
import subprocess
import sys
from pathlib import Path
from datetime import datetime
import pytz
import logging

# Configuration
TIMEZONE = 'Asia/Kolkata'
UPDATE_TIME = "16:00"  # 4:00 PM
BASE_DIR = Path(__file__).parent
LOG_DIR = BASE_DIR / 'logs'
LOG_DIR.mkdir(exist_ok=True)

# Setup logging
LOG_FILE = LOG_DIR / f'auto_scheduler_{datetime.now().strftime("%Y%m%d")}.log'
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(LOG_FILE, encoding='utf-8'),
        logging.StreamHandler(sys.stdout)
    ]
)
logger = logging.getLogger(__name__)

def get_ist_time():
    """Get current IST time"""
    ist = pytz.timezone(TIMEZONE)
    return datetime.now(ist)

def run_update():
    """Execute the stock data update"""
    try:
        current_time = get_ist_time()
        logger.info("="*70)
        logger.info(f"Scheduled update triggered at: {current_time.strftime('%Y-%m-%d %H:%M:%S %Z')}")
        logger.info("="*70)
        
        # Run the update script
        result = subprocess.run(
            [sys.executable, 'update_daily_data.py'],
            cwd=BASE_DIR,
            capture_output=True,
            text=True
        )
        
        if result.returncode == 0:
            logger.info("✓ Update completed successfully!")
        else:
            logger.error(f"✗ Update failed with code: {result.returncode}")
            if result.stderr:
                logger.error(f"Error: {result.stderr}")
        
    except Exception as e:
        logger.error(f"Error running update: {e}")

def main():
    """Main scheduler loop"""
    print("\n" + "="*70)
    print("CONTINUOUS STOCK DATA SCHEDULER".center(70))
    print("="*70)
    
    current_time = get_ist_time()
    print(f"\nStarted: {current_time.strftime('%Y-%m-%d %H:%M:%S %Z')}")
    print(f"Update Time: {UPDATE_TIME} IST daily")
    print(f"Log File: {LOG_FILE}")
    print("\nThis window must stay open for automation to work!")
    print("Minimize this window - DO NOT CLOSE IT")
    print("\nPress Ctrl+C to stop the scheduler")
    print("="*70 + "\n")
    
    # Schedule the job
    schedule.every().day.at(UPDATE_TIME).do(run_update)
    
    # Optional: Run immediately on startup
    response = input("Run update now? (y/n): ").strip().lower()
    if response == 'y':
        print("\nRunning immediate update...")
        run_update()
    
    # Show next run time
    next_run = schedule.next_run()
    if next_run:
        ist = pytz.timezone(TIMEZONE)
        next_run_ist = next_run.astimezone(ist)
        print(f"\nNext scheduled run: {next_run_ist.strftime('%Y-%m-%d %H:%M:%S %Z')}\n")
    
    logger.info("Scheduler started - waiting for scheduled time...")
    
    # Keep running
    try:
        while True:
            schedule.run_pending()
            time.sleep(60)  # Check every minute
            
    except KeyboardInterrupt:
        print("\n\nScheduler stopped by user")
        logger.info("Scheduler stopped")

if __name__ == "__main__":
    main()