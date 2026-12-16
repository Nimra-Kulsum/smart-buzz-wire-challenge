"""WSGI entrypoint for PythonAnywhere, Gunicorn, or Waitress."""

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)

from app import app as application  # noqa: E402, F401
