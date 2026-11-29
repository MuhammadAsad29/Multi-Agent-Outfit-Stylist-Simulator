"""Vercel entrypoint shim.

Vercel's Python runtime loads a top-level ASGI object named ``app`` from one of
``app.py`` / ``index.py`` / ``server.py`` / ``main.py`` / ``wsgi.py`` /
``asgi.py``. The real application lives in ``app/main.py``; this file only
re-exports it, so deploying needs no custom entrypoint configuration and no
build step.

Locally this file is unused — run ``uvicorn app.main:app`` instead.
"""

from app.main import app  # noqa: F401

__all__ = ["app"]
