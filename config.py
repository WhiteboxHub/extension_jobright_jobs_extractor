import os
from dotenv import load_dotenv

load_dotenv()

# --- User Configuration ---
# Your JobRight.ai Credentials
EMAIL = os.getenv("JOBRIGHT_EMAIL", "tsarojni24@gmail.com")
PASSWORD = os.getenv("JOBRIGHT_PASSWORD", "tsarojni24@gmail.com")

# Job Search Preferences
SEARCH_KEYWORDS = ["AI Engineer", "Machine Learning Engineer"]
LOCATION = "United States"
# Bot Settings
HEADLESS = False  # Set to True to run invisible
SLOW_MO = 1000    # Slow down execution by N ms for better visibility/human-like behavior
TIMEOUT = 30000   # Default timeout in ms

# --- WBL API Configuration ---
WBL_API_URL = os.getenv('WBL_API_URL', 'https://api.whiteboxhub.com')
WBL_API_TOKEN = os.getenv('WBL_API_TOKEN', '')
WBL_EMAIL = os.getenv('WBL_EMAIL', '')
WBL_PASSWORD = os.getenv('WBL_PASSWORD', '')
JOB_UNIQUE_ID = os.getenv('JOB_UNIQUE_ID', 'job_right_extractor')
EMPLOYEE_ID = int(os.getenv('EMPLOYEE_ID', '411'))
SELECTED_CANDIDATE_ID = int(os.getenv('SELECTED_CANDIDATE_ID', '0'))
