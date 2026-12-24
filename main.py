"""Vercel entrypoint.

Serverless runtimes do not always run the ASGI lifespan, so tables and the
demo seed are ensured at import. Both steps are idempotent.
"""

from backend.database import init_database
from backend.main import app

init_database()

__all__ = ["app"]
