"""Starlette application factory and session/auth middleware.

Wires routes, static files, the authentication gate, and startup migrations.
Exposes a module-level ``app`` for ``uvicorn home.app:app``.
"""

from __future__ import annotations

from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from pathlib import Path

from starlette.applications import Starlette
from starlette.middleware import Middleware
from starlette.middleware.base import BaseHTTPMiddleware, RequestResponseEndpoint
from starlette.requests import Request
from starlette.responses import RedirectResponse, Response
from starlette.routing import Mount, Route
from starlette.staticfiles import StaticFiles

from home import web
from home.auth import routes as auth_routes
from home.auth import service as auth_service
from home.config import Settings, load_settings
from home.db import db, run_migrations

PUBLIC_PATHS = frozenset({"/login", "/setup", "/reset"})


class SessionAuthMiddleware(BaseHTTPMiddleware):
    """Load the session for each request and gate access to protected pages."""

    async def dispatch(
        self, request: Request, call_next: RequestResponseEndpoint
    ) -> Response:
        """Attach session state and redirect unauthenticated users to sign-in.

        Loads and refreshes the session (enforcing idle expiry), stores
        ``authenticated`` and ``session_id`` on ``request.state``, and redirects to
        ``/login`` when an unauthenticated request targets a non-public path.

        Args:
            request: The incoming request.
            call_next: The downstream handler to invoke when access is allowed.

        Returns:
            Response: The downstream response, or a redirect to ``/login``.
        """
        settings: Settings = request.app.state.settings
        session_id = request.cookies.get(web.SESSION_COOKIE)
        async with db(settings) as conn:
            session = await auth_service.load_session(conn, settings, session_id)
            await conn.commit()
        request.state.authenticated = session is not None
        request.state.session_id = session_id if session is not None else None

        path = request.url.path
        is_public = path.startswith("/static") or path in PUBLIC_PATHS
        if not request.state.authenticated and not is_public:
            return RedirectResponse("/login", status_code=303)
        return await call_next(request)


async def index(request: Request) -> Response:
    """Render the authenticated dashboard landing page (``GET /``).

    Args:
        request: The incoming request (authentication enforced by middleware).

    Returns:
        Response: The rendered dashboard.
    """
    return web.render(request, "index.html")


def create_app(settings: Settings | None = None) -> Starlette:
    """Build and configure the Starlette application.

    Args:
        settings: Optional settings to inject (used by tests); when omitted,
            settings are loaded from the environment.

    Returns:
        Starlette: The configured application with routes, middleware, and a
        startup handler that applies database migrations.
    """
    settings = settings or load_settings()
    static_dir = Path(__file__).parent / "static"

    @asynccontextmanager
    async def lifespan(_app: Starlette) -> AsyncIterator[None]:
        """Apply pending database migrations before serving requests.

        Args:
            _app: The application starting up (unused).

        Yields:
            None
        """
        await run_migrations(settings)
        yield

    routes = [
        Route("/", index, methods=["GET"]),
        Route("/setup", auth_routes.setup, methods=["GET", "POST"]),
        Route("/login", auth_routes.login, methods=["GET", "POST"]),
        Route("/logout", auth_routes.logout, methods=["POST"]),
        Route("/reset", auth_routes.reset, methods=["GET", "POST"]),
        Route(
            "/recovery-code/regenerate",
            auth_routes.regenerate_recovery,
            methods=["POST"],
        ),
        Mount("/static", app=StaticFiles(directory=str(static_dir)), name="static"),
    ]

    app = Starlette(
        debug=settings.debug,
        routes=routes,
        middleware=[Middleware(SessionAuthMiddleware)],
        lifespan=lifespan,
    )
    app.state.settings = settings
    return app


app = create_app()
