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
from home.attachments import routes as attachments_routes
from home.auth import routes as auth_routes
from home.auth import service as auth_service
from home.config import Settings, load_settings
from home.db import db, run_migrations
from home.household import routes as household_routes
from home.household import service as household_service
from home.maintenance import routes as maintenance_routes
from home.property import areas_routes, areas_service, profile_routes, profile_service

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


class SecurityHeadersMiddleware(BaseHTTPMiddleware):
    """Add conservative security headers to every response."""

    async def dispatch(
        self, request: Request, call_next: RequestResponseEndpoint
    ) -> Response:
        """Attach baseline security headers to the downstream response.

        Args:
            request: The incoming request.
            call_next: The downstream handler.

        Returns:
            Response: The response with security headers applied.
        """
        response = await call_next(request)
        response.headers.setdefault("X-Content-Type-Options", "nosniff")
        response.headers.setdefault("X-Frame-Options", "DENY")
        response.headers.setdefault("Referrer-Policy", "no-referrer")
        return response


async def index(request: Request) -> Response:
    """Render the authenticated dashboard with a short property summary.

    Args:
        request: The incoming request (authentication enforced by middleware).

    Returns:
        Response: The rendered dashboard, including the profile and counts.
    """
    settings: Settings = request.app.state.settings
    async with db(settings) as conn:
        profile = await profile_service.get_profile(conn)
        member_count = len(await household_service.list_members(conn))
        area_count = len(await areas_service.list_areas(conn))
    return web.render(
        request,
        "index.html",
        {"profile": profile, "member_count": member_count, "area_count": area_count},
    )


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
        Route("/property", profile_routes.profile, methods=["GET", "POST"]),
        Route("/members", household_routes.members, methods=["GET", "POST"]),
        Route("/members/new", household_routes.member_new, methods=["GET"]),
        Route("/members/{id:int}", household_routes.member_detail, methods=["GET", "POST"]),
        Route("/members/{id:int}/archive", household_routes.member_archive, methods=["POST"]),
        Route(
            "/members/{id:int}/unarchive",
            household_routes.member_unarchive,
            methods=["POST"],
        ),
        Route("/areas", areas_routes.areas, methods=["GET", "POST"]),
        Route("/areas/{id:int}", areas_routes.area_update, methods=["POST"]),
        Route("/areas/{id:int}/archive", areas_routes.area_archive, methods=["POST"]),
        Route("/areas/{id:int}/unarchive", areas_routes.area_unarchive, methods=["POST"]),
        Route("/maintenance", maintenance_routes.maintenance, methods=["GET", "POST"]),
        Route("/maintenance/new", maintenance_routes.item_new, methods=["GET"]),
        Route("/maintenance/upcoming", maintenance_routes.upcoming, methods=["GET"]),
        Route("/maintenance/calendar", maintenance_routes.calendar_view, methods=["GET"]),
        Route("/maintenance/recurring/new", maintenance_routes.recurring_new, methods=["GET"]),
        Route("/maintenance/recurring", maintenance_routes.recurring_create, methods=["POST"]),
        Route(
            "/maintenance/recurring/{id:int}",
            maintenance_routes.recurring_detail,
            methods=["GET", "POST"],
        ),
        Route(
            "/maintenance/recurring/{id:int}/archive",
            maintenance_routes.recurring_archive,
            methods=["POST"],
        ),
        Route(
            "/maintenance/recurring/{id:int}/unarchive",
            maintenance_routes.recurring_unarchive,
            methods=["POST"],
        ),
        Route("/maintenance/{id:int}", maintenance_routes.item_detail, methods=["GET", "POST"]),
        Route("/maintenance/{id:int}/start", maintenance_routes.work_start, methods=["POST"]),
        Route("/maintenance/{id:int}/complete", maintenance_routes.work_complete, methods=["POST"]),
        Route("/maintenance/{id:int}/skip", maintenance_routes.work_skip, methods=["POST"]),
        Route("/maintenance/{id:int}/reopen", maintenance_routes.work_reopen, methods=["POST"]),
        Route("/maintenance/{id:int}/postpone", maintenance_routes.work_postpone, methods=["POST"]),
        Route("/attachments/{id:int}", attachments_routes.download, methods=["GET"]),
        Route(
            "/attachments/{id:int}/delete",
            attachments_routes.delete_attachment,
            methods=["POST"],
        ),
        Route(
            "/{owner_type:str}/{owner_id:int}/attachments",
            attachments_routes.upload,
            methods=["POST"],
        ),
        Mount("/static", app=StaticFiles(directory=str(static_dir)), name="static"),
    ]

    app = Starlette(
        debug=settings.debug,
        routes=routes,
        middleware=[
            Middleware(SecurityHeadersMiddleware),
            Middleware(SessionAuthMiddleware),
        ],
        lifespan=lifespan,
    )
    app.state.settings = settings
    return app


app = create_app()
