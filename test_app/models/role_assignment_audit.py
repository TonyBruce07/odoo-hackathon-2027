# models/role_assignment_audit.py

# base.group_system is Odoo’s Administration / Settings group. For a hackathon where non-admin users can delegate roles, 
# replace this with your own group (e.g., test_app.group_role_delegator) and ideally check that 
# group is in a delegatable allowlist so a manager can’t grant themselves superuser access.

from odoo import api, fields, models
from odoo.exceptions import AccessError


class RoleAssignmentAudit(models.Model):
    _name = "test_app.role.assignment.audit"
    _description = "Role Assignment Audit Log"
    _order = "create_date desc, id desc"

    target_user_id = fields.Many2one(
        "res.users", required=True, ondelete="cascade", index=True
    )
    group_id = fields.Many2one(
        "res.groups", required=True, ondelete="cascade", index=True
    )
    actor_user_id = fields.Many2one(
        "res.users",
        required=True,
        default=lambda self: self.env.user,
        ondelete="restrict",
        index=True,
    )
    action = fields.Selection(
        [("grant", "Grant"), ("revoke", "Revoke")],
        required=True,
    )
    expires_at = fields.Datetime()
    reason = fields.Text()

    @api.model
    def apply_role_change(self, target_user, group, action, reason=None, expires_at=None):
        """Delegate group membership safely and record an audit row."""
        actor = self.env.user
        # Enforce delegation policy in Python (replace with your explicit delegator group check)
        if not actor.has_group("base.group_system"):
            raise AccessError("You are not allowed to assign or revoke roles.")

        if action == "grant":
            group.sudo().write({"user_ids": [fields.Command.link(target_user.id)]})
        elif action == "revoke":
            group.sudo().write({"user_ids": [fields.Command.unlink(target_user.id)]})
        else:
            raise ValueError(f"Unsupported action: {action}")

        return self.create({
            "target_user_id": target_user.id,
            "group_id": group.id,
            "actor_user_id": actor.id,
            "action": action,
            "reason": reason,
            "expires_at": expires_at,
        })