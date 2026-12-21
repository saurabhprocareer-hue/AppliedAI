"""Shared settings for every agent in the package."""

import os

# Override with WEALTH_COACH_MODEL in .env to try a different Gemini model.
MODEL_NAME = os.getenv("WEALTH_COACH_MODEL", "gemini-3.5-flash-lite")
