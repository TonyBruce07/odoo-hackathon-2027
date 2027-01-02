# from odoo import http


# class TestApp(http.Controller):
#     @http.route('/test_app/test_app', auth='public')
#     def index(self, **kw):
#         return "Hello, world"

#     @http.route('/test_app/test_app/objects', auth='public')
#     def list(self, **kw):
#         return http.request.render('test_app.listing', {
#             'root': '/test_app/test_app',
#             'objects': http.request.env['test_app.test_app'].search([]),
#         })

#     @http.route('/test_app/test_app/objects/<model("test_app.test_app"):obj>', auth='public')
#     def object(self, obj, **kw):
#         return http.request.render('test_app.object', {
#             'object': obj
#         })

import re
from odoo import http
from odoo.exceptions import AccessError
from odoo.http import request

class DashboardController(http.Controller):

    @http.route("/custom/dashboard", type="http", auth="user", website=True, methods=["GET"])
    def custom_dashboard(self, **params):
        return request.render("test_app.dashboard_page", {})

    @http.route("/custom/dashboard/data", type="http", auth="user", methods=["GET"])
    def custom_dashboard_data(self, date_from=None, date_to=None, limit=5, **params):
        try:
            limit_int = max(1, min(int(limit), 50))
        except (TypeError, ValueError):
            limit_int = 5

        payload = request.env["test_app.dashboard.service"].get_dashboard_payload(
            date_from=date_from,
            date_to=date_to,
            limit=limit_int,
        )
        return request.make_json_response(payload)

EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


class AuthDelegationController(http.Controller):

    @http.route("/custom/register", type="http", auth="public", website=True, methods=["GET", "POST"], csrf=True)
    def custom_register(self, **post):
        if request.httprequest.method == "GET":
            return request.render("test_app.register_page", {"values": {}, "error": None})

        full_name = (post.get("full_name") or "").strip()
        email = (post.get("email") or "").strip().lower()
        password = post.get("password") or ""
        confirm_password = post.get("confirm_password") or ""
        values = {"full_name": full_name, "email": email}

        if not full_name or not email or not password or not confirm_password:
            return request.render("test_app.register_page", {"values": values, "error": "missing_fields"})

        if not EMAIL_RE.match(email):
            return request.render("test_app.register_page", {"values": values, "error": "invalid_email"})

        if len(password) < 8:
            return request.render("test_app.register_page", {"values": values, "error": "weak_password"})

        if password != confirm_password:
            return request.render("test_app.register_page", {"values": values, "error": "password_mismatch"})

        Users = request.env["res.users"].sudo()
        if Users.search_count([("login", "=", email)]):
            return request.render("test_app.register_page", {"values": values, "error": "email_taken"})

        default_group = request.env.ref("base.group_user")
        Users.create({
            "name": full_name,
            "login": email,
            "password": password,
            "group_ids": [(6, 0, [default_group.id])],
        })
        return request.redirect("/web/login?registered=1")

    @http.route("/custom/roles/assign", type="http", auth="user", website=True, methods=["POST"], csrf=True)
    def assign_role(self, **post):
        try:
            target_user_id = int(post.get("target_user_id", 0))
            group_id = int(post.get("group_id", 0))
        except (TypeError, ValueError):
            return request.redirect("/web?role_error=invalid_action")

        action = (post.get("action") or "").strip()
        reason = (post.get("reason") or "").strip() or None

        target_user = request.env["res.users"].sudo().browse(target_user_id).exists()
        group = request.env["res.groups"].sudo().browse(group_id).exists()
        if not target_user or not group:
            return request.redirect("/web?role_error=not_found")

        if action not in ("grant", "revoke"):
            return request.redirect("/web?role_error=invalid_action")

        try:
            request.env["test_app.role.assignment.audit"].apply_role_change(
                target_user=target_user,
                group=group,
                action=action,
                reason=reason,
            )
        except AccessError:
            return request.redirect("/web?role_error=forbidden_role")

        return request.redirect("/web?role_updated=1")