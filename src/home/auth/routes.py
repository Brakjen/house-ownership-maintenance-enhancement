"""HTTP routes for authentication: setup, login/logout, reset, recovery.

Each handler dispatches by method where needed. All state-changing POSTs validate
a CSRF token. Handlers open their own short-lived database connection.
"""

from __future__ import annotations

from starlette.requests import Request
from starlette.responses import RedirectResponse, Response

from home import web
from home.auth import service
from home.config import Settings
from home.db import db
from home.property import areas_service


async def setup(request: Request) -> Response:
    """Handle first-run account creation (``GET``/``POST /setup``).

    GET shows the setup form (or redirects to ``/login`` when an account already
    exists). POST validates input, creates the account, generates and displays the
    one-time recovery code, and signs the homeowner in.

    Args:
        request: The incoming request.

    Returns:
        Response: The setup form, the recovery-code page (with a session cookie),
        or a redirect.
    """
    settings: Settings = request.app.state.settings
    async with db(settings) as conn:
        if await service.account_exists(conn):
            return RedirectResponse("/login", status_code=303)

        if request.method == "GET":
            return web.render(request, "auth/setup.html")

        form = await request.form()
        if not web.validate_csrf(request, form):
            return web.render(request, "auth/setup.html", {"error": "common.required"}, 403)
        username = str(form.get("username", "")).strip()
        password = str(form.get("password", ""))
        confirm = str(form.get("confirm_password", ""))
        error = None
        if not username:
            error = "error.username_required"
        elif service.password_error(settings, password):
            error = service.password_error(settings, password)
        elif password != confirm:
            error = "error.password_mismatch"
        if error:
            return web.render(request, "auth/setup.html", {"error": error}, 400)

        recovery_code = service.generate_recovery_code(settings.recovery_code_length)
        await service.create_account(conn, username, password, recovery_code)
        await areas_service.seed_default_areas(conn)
        session_id = await service.create_session(conn, settings)
        await conn.commit()

        response = web.render(
            request, "auth/setup_recovery.html", {"recovery_code": recovery_code}
        )
        web.set_session_cookie(response, session_id, settings)
        return response


async def login(request: Request) -> Response:
    """Handle sign-in (``GET``/``POST /login``).

    GET shows the sign-in form (or redirects to ``/setup`` when no account exists).
    POST authenticates, applying lockout, and on success starts a session.

    Args:
        request: The incoming request.

    Returns:
        Response: The login form, or a redirect to ``/`` on success.
    """
    settings: Settings = request.app.state.settings
    async with db(settings) as conn:
        if not await service.account_exists(conn):
            return RedirectResponse("/setup", status_code=303)

        if request.method == "GET":
            return web.render(request, "auth/login.html")

        form = await request.form()
        if not web.validate_csrf(request, form):
            return web.render(request, "auth/login.html", {"error": "login.error"}, 403)
        username = str(form.get("username", "")).strip()
        password = str(form.get("password", ""))
        ok, locked = await service.authenticate(conn, settings, username, password)
        if ok:
            session_id = await service.create_session(conn, settings)
            await conn.commit()
            response = RedirectResponse("/", status_code=303)
            web.set_session_cookie(response, session_id, settings)
            return response
        await conn.commit()
        error = "login.locked" if locked else "login.error"
        return web.render(request, "auth/login.html", {"error": error}, 401)


async def logout(request: Request) -> Response:
    """End the current session and clear the session cookie (``POST /logout``).

    Args:
        request: The incoming request.

    Returns:
        Response: A redirect to ``/login`` with the session cookie cleared.
    """
    settings: Settings = request.app.state.settings
    form = await request.form()
    if not web.validate_csrf(request, form):
        return web.render(request, "index.html", {"error": "common.required"}, 403)
    session_id = getattr(request.state, "session_id", None)
    async with db(settings) as conn:
        await service.delete_session(conn, session_id)
        await conn.commit()
    response = RedirectResponse("/login", status_code=303)
    web.clear_session_cookie(response)
    return response


async def reset(request: Request) -> Response:
    """Handle password reset via recovery code (``GET``/``POST /reset``).

    Args:
        request: The incoming request.

    Returns:
        Response: The reset form, or the login page with a success notice.
    """
    settings: Settings = request.app.state.settings
    if request.method == "GET":
        return web.render(request, "auth/reset.html")

    form = await request.form()
    if not web.validate_csrf(request, form):
        return web.render(request, "auth/reset.html", {"error": "reset.error"}, 403)
    username = str(form.get("username", "")).strip()
    recovery_code = str(form.get("recovery_code", "")).strip()
    new_password = str(form.get("new_password", ""))
    if service.password_error(settings, new_password):
        return web.render(
            request, "auth/reset.html", {"error": "error.password_too_short"}, 400
        )
    async with db(settings) as conn:
        ok = await service.reset_password_with_recovery(
            conn, username, recovery_code, new_password
        )
        await conn.commit()
    if not ok:
        return web.render(request, "auth/reset.html", {"error": "reset.error"}, 400)
    return web.render(request, "auth/login.html", {"notice": "reset.done"})


async def regenerate_recovery(request: Request) -> Response:
    """Regenerate the recovery code for the signed-in homeowner (``POST``).

    Args:
        request: The incoming request (authentication enforced by middleware).

    Returns:
        Response: The recovery-code page showing the new code once.
    """
    settings: Settings = request.app.state.settings
    form = await request.form()
    if not web.validate_csrf(request, form):
        return web.render(request, "index.html", {"error": "common.required"}, 403)
    async with db(settings) as conn:
        code = await service.regenerate_recovery_code(conn, settings)
        await conn.commit()
    return web.render(request, "auth/setup_recovery.html", {"recovery_code": code})
