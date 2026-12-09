import os
from pathlib import Path

from dotenv import load_dotenv

# load backend/.env if present; variables already set in the shell win
load_dotenv(Path(__file__).resolve().parent / ".env", override=False)

AWS_REGION = os.getenv("AWS_REGION", "us-east-1")

# Provider used by the stable services.bedrock facade. Bedrock remains available
# for existing deployments and can be selected with LLM_PROVIDER=bedrock.
LLM_PROVIDER = os.getenv("LLM_PROVIDER", "openai").strip().lower()

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "").strip()
OPENAI_MODEL = os.getenv("OPENAI_MODEL", "gpt-6-luna")
OPENAI_MAX_TOKENS = int(os.getenv("OPENAI_MAX_TOKENS", "1024"))
OPENAI_TIMEOUT_S = int(os.getenv("OPENAI_TIMEOUT_S", "60"))
OPENAI_MOCK = os.getenv("OPENAI_MOCK", "auto").strip().lower()
OPENAI_REASONING_EFFORT = os.getenv("OPENAI_REASONING_EFFORT", "none").strip().lower()

AGENT_TURN_MAX_CALLS = int(os.getenv("AGENT_TURN_MAX_CALLS", "4"))
AGENT_SESSION_MAX_CALLS = int(os.getenv("AGENT_SESSION_MAX_CALLS", "24"))
AGENT_MAX_OUTPUT_TOKENS = int(os.getenv("AGENT_MAX_OUTPUT_TOKENS", "1800"))
AGENT_TIMEOUT_S = int(os.getenv("AGENT_TIMEOUT_S", "20"))

QUIZ_MAX_OUTPUT_TOKENS = int(os.getenv("QUIZ_MAX_OUTPUT_TOKENS", "4000"))
QUIZ_MAX_QUESTIONS = int(os.getenv("QUIZ_MAX_QUESTIONS", "10"))
# second-opinion check of each generated answer key against its quoted passage (one extra call per question)
QUIZ_KEY_CHECK = os.getenv("QUIZ_KEY_CHECK", "true").strip().lower() in ("1", "true", "yes")
QUIZ_KEY_CHECK_MODEL = os.getenv("QUIZ_KEY_CHECK_MODEL", "").strip() or None  # default: OPENAI_MODEL

# model alias (see services/bedrock.py MODEL_ALIASES) or a full Bedrock model / inference profile id
BEDROCK_MODEL = os.getenv("BEDROCK_MODEL", "nova-pro")

# "auto" = mock only when boto3 finds no AWS credentials, "true" = always mock, "false" = never mock
BEDROCK_MOCK = os.getenv("BEDROCK_MOCK", "auto").strip().lower()

BEDROCK_MAX_TOKENS = int(os.getenv("BEDROCK_MAX_TOKENS", "1024"))
BEDROCK_TIMEOUT_S = int(os.getenv("BEDROCK_TIMEOUT_S", "60"))

# where the SQLite files live (sessions/accounts, quiz bank, agent sessions). On a host whose disk is wiped on
# each deploy, point this at a mounted persistent disk, e.g. DATA_DIR=/var/data on Render.
DATA_DIR = Path(os.getenv("DATA_DIR", "") or Path(__file__).resolve().parent)

# SQLAlchemy URL; a local SQLite file by default, a postgresql:// URL works too
DATABASE_URL = os.getenv("DATABASE_URL", f"sqlite:///{DATA_DIR / 'amr_jagruti.db'}")

# sign-in: demo ASHA and supervisor accounts are created on first use unless this is false
SEED_DEMO_USERS = os.getenv("SEED_DEMO_USERS", "true").strip().lower() in ("1", "true", "yes")
AUTH_TOKEN_HOURS = int(os.getenv("AUTH_TOKEN_HOURS", "12"))

# the only browser origin allowed to call this API
FRONTEND_ORIGIN = os.getenv("FRONTEND_ORIGIN", "http://localhost:3000")
