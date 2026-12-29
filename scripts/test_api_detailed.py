#!/usr/bin/env python3
"""Test the learning recommendations API with detailed error handling."""

import os
import sys
from pathlib import Path

# Add project root to path
PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

# Add api-gateway app directory to path
API_GATEWAY_APP = PROJECT_ROOT / "apps" / "api-gateway"
if str(API_GATEWAY_APP) not in sys.path:
    sys.path.insert(0, str(API_GATEWAY_APP))

from psycopg import connect
from psycopg.rows import dict_row
from algorithms.recommendation.learning import build_learning_recommendation

# Import from api-gateway app directory
sys.path.insert(0, str(API_GATEWAY_APP / "app"))
from learning_repository import fetch_learning_context

# Set database connection parameters
os.environ["DB_HOST"] = "127.0.0.1"
os.environ["DB_PORT"] = "5432"
os.environ["DB_NAME"] = "zhihang"
os.environ["DB_USER"] = "postgres"
os.environ["DB_PASSWORD"] = "123456"

host = os.getenv("DB_HOST", "127.0.0.1").strip() or "127.0.0.1"
port = int(os.getenv("DB_PORT", "5432").strip() or "5432")
db_name = os.getenv("DB_NAME", "zhihang").strip() or "zhihang"
default_db_user = os.getenv("USER", "postgres")
db_user = os.getenv("DB_USER", default_db_user).strip() or default_db_user
db_password = os.getenv("DB_PASSWORD", "123456")

connect_kwargs = {
    "host": host,
    "port": port,
    "dbname": db_name,
    "user": db_user,
    "row_factory": dict_row,
}
if db_password:
    connect_kwargs["password"] = db_password

print("Connecting to database...")
conn = connect(**connect_kwargs)

# Import the function that's failing
from apps.api_gateway.app.learning_repository import fetch_learning_context

try:
    print("\nCalling fetch_learning_context for user_id=2, target_job_id=401...")
    context = fetch_learning_context(conn, 2, 401)
    print("[OK] Context fetched successfully!")
    print(f"   User profile keys: {list(context['user_profile'].keys())}")
    print(f"   Job requirement keys: {list(context['job_requirement'].keys())}")
    print(f"   Learning resources count: {len(context['learning_resources'])}")

    # Now try to build the recommendation
    print("\nBuilding learning recommendation...")
    recommendation = build_learning_recommendation(
        context["user_profile"],
        context["job_requirement"],
        context["learning_resources"],
        available_hours_per_week=8,
        target_weeks=4,
    )
    print("[OK] Recommendation built successfully!")
    print(f"   Keys: {list(recommendation.keys())}")

except Exception as e:
    print(f"\n[ERROR] {type(e).__name__}: {e}")
    import traceback
    traceback.print_exc()
finally:
    conn.close()
