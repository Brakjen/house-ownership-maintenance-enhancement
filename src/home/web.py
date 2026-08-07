"""Web utilities: Jinja2 templating, CSRF protection, and cookie helpers.

Centralizes HTML rendering so every page gets a CSRF token and consistent
localization, and provides small helpers for the session and CSRF cookies.
"""

from __future__ import annotations

import secrets
from pathlib import Path
from typing import Any

from jinja2 import Environment, FileSystemLoader, select_autoescape
from starlette.requests import Request
from starlette.responses import HTMLResponse, Response

from home.config import Settings
from home.i18n import t

SESSION_COOKIE = "home_session"
CSRF_COOKIE = "home_csrf"
CSRF_FIELD = "_csrf"

_env = Environment(
    loader=FileSystemLoader(str(Path(__file__).parent / "templates")),
    autoescape=select_autoescape(["html"]),
)
_env.globals["t"] = t


def _static_version() -> str:
    """Return a cache-busting version token for the bundled static assets.

    The token is the latest modification time (in nanoseconds) across all files
    under the package ``static`` directory, so it changes whenever any CSS or JS
    asset is edited or the server is redeployed, forcing browsers to refetch.

    Returns:
        str: The version token used as a ``?v=`` query on static asset URLs.
    """
    static_dir = Path(__file__).parent / "static"
    latest = 0
    for path in static_dir.rglob("*"):
        if path.is_file():
            latest = max(latest, path.stat().st_mtime_ns)
    return str(latest)


STATIC_VERSION = _static_version()


def render(
    request: Request,
    template_name: str,
    context: dict[str, Any] | None = None,
    status_code: int = 200,
) -> HTMLResponse:
    """Render a template to an HTML response, ensuring a CSRF token is present.

    A CSRF token is read from the request cookie or freshly generated; it is made
    available to the template as ``csrf_token`` and, when new, set as a cookie on
    the response (double-submit pattern).

    Args:
        request: The incoming request (used for cookies, state, and app settings).
        template_name: The template path relative to the templates directory.
        context: Optional template context values.
        status_code: HTTP status code for the response.

    Returns:
        HTMLResponse: The rendered response, with a CSRF cookie set when newly issued.
    """
    settings: Settings = request.app.state.settings
    token = request.cookies.get(CSRF_COOKIE)
    issue_cookie = token is None
    if token is None:
        token = secrets.token_urlsafe(32)

    ctx: dict[str, Any] = dict(context or {})
    ctx.setdefault("csrf_token", token)
    ctx.setdefault("request", request)
    ctx.setdefault("authenticated", getattr(request.state, "authenticated", False))
    ctx.setdefault("static_version", STATIC_VERSION)

    html = _env.get_template(template_name).render(**ctx)
    response = HTMLResponse(html, status_code=status_code)
    if issue_cookie:
        response.set_cookie(
            CSRF_COOKIE,
            token,
            httponly=True,
            samesite="lax",
            secure=settings.secure_cookies,
        )
    return response


def validate_csrf(request: Request, form: Any) -> bool:
    """Check that a submitted form carries the matching CSRF token.

    Args:
        request: The incoming request (source of the CSRF cookie).
        form: The parsed form mapping (must expose ``.get``).

    Returns:
        bool: True when the form token matches the cookie token, otherwise False.
    """
    cookie_token = request.cookies.get(CSRF_COOKIE)
    form_token = form.get(CSRF_FIELD)
    if not cookie_token or not form_token:
        return False
    return secrets.compare_digest(str(cookie_token), str(form_token))


def set_session_cookie(response: Response, session_id: str, settings: Settings) -> None:
    """Attach the session cookie to a response.

    Args:
        response: The response to modify.
        session_id: The opaque session identifier to store.
        settings: Application settings controlling the Secure flag.

    Returns:
        None
    """
    response.set_cookie(
        SESSION_COOKIE,
        session_id,
        httponly=True,
        samesite="lax",
        secure=settings.secure_cookies,
    )


def clear_session_cookie(response: Response) -> None:
    """Remove the session cookie from the client (sign-out).

    Args:
        response: The response to modify.

    Returns:
        None
    """
    response.delete_cookie(SESSION_COOKIE)
