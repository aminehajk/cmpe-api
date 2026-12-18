"""
Dev-only dependency overrides for local execution (ENVIRONMENT=LOCAL).

Bypasses JWT validation and Astro calls by returning a hardcoded User.
The dev identity can be customised via environment variables:
  - DEV_PERSOID    (default: "local-dev")
  - DEV_TEAM       (default: "3P30")
  - DEV_TEAM_LEVEL admin teams 3P30/3P40 give SecurityLevel.ADMIN automatically

This module must never be imported in production paths — it is only called
from app.py when ENVIRONMENT=LOCAL.
"""

import os

from dotenv import load_dotenv
from fastapi import FastAPI

from ei.cmpe.cmpe_api.schemas.user import User
from ei.cmpe.cmpe_api.security.level import SecurityLevel


def _make_dev_user() -> User:
    load_dotenv(dotenv_path=os.getenv("ENV_PATH"), override=True)
    persoid = os.getenv("DEV_PERSOID", "persoid")
    team = os.getenv("DEV_TEAM", "3P30")
    # 3P30 / 3P40 are admin teams per SecurityHandler logic
    level = SecurityLevel.ADMIN if team in {"3P30", "3P40"} else SecurityLevel.USER
    return User(persoid=persoid, teams=[team], level=level, official_team=team)


def setup_dev_overrides(app: FastAPI) -> None:
    """
    Register dependency overrides that bypass external auth for local dev.
    Called once at app startup when ENVIRONMENT=LOCAL.
    """
    from ei.cmpe.cmpe_api.dependencies.security import admin_authorization, user_authorization

    dev_user = _make_dev_user()

    app.dependency_overrides[admin_authorization] = lambda: dev_user
    app.dependency_overrides[user_authorization] = lambda: dev_user
