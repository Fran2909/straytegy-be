import os
from pathlib import Path

from dotenv import load_dotenv

# Sale di 3 livelli da app/core/config.py fino alla root del progetto
ROOT_DIR = Path(__file__).resolve().parent.parent.parent
load_dotenv(ROOT_DIR / ".env")

DATABASE_URL = os.environ["DATABASE_URL"]
JWT_SECRET = os.environ["JWT_SECRET"]
