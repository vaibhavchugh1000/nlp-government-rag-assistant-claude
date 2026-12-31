"""Shared pytest setup.

Puts the project folder on the import path so tests can import the app's
modules (chunker, cleaner, ...) directly.
"""
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))
