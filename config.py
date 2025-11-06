import os
from dotenv import load_dotenv

load_dotenv()

CALENDLY_ACCESS_TOKEN=os.getenv("CALENDLY_ACCESS_TOKEN")
CALENDLY_BASE_URL=os.getenv("CALENDLY_BASE_URL")
TIME_ZONE=os.getenv("TIME_ZONE")