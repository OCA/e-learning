# Copyright 2026 Graeme Gellatly <gdgellatly@gmail.com>
# License LGPL-3.0 or later (https://www.gnu.org/licenses/lgpl).

from odoo import api, fields, models
from odoo.exceptions import ValidationError
from odoo.fields import Domain


def _fallback_to_attendees(channels):
    channels.write({"visibility": "members", "enroll": "invite"})


class SlideChannel(models.Model):
    _inherit = "slide.channel"

    visibility = fields.Selection(
        selection_add=[
            ("employees", "Internal Users"),
            ("groups", "Selected Groups"),
        ],
        ondelete={
            "employees": _fallback_to_attendees,
            "groups": _fallback_to_attendees,
        },
    )
    visibility_group_ids = fields.Many2many(
        "res.groups",
        relation="slide_channel_visibility_group_rel",
        string="Visible to Groups",
        help="Users in any of these groups can see the course and, when "
        "enrollment is open, join it.",
    )

    @api.constrains("visibility", "visibility_group_ids")
    def _check_visibility_group_ids(self):
        for channel in self:
            if channel.visibility == "groups" and not channel.visibility_group_ids:
                raise ValidationError(
                    self.env._("Select at least one group for course %s.", channel.name)
                )

    @api.depends("visibility", "visibility_group_ids", "is_member")
    @api.depends_context("uid")
    def _compute_is_visible(self):
        result = super()._compute_is_visible()
        user = self.env.user
        is_internal = user.has_group("base.group_user")
        user_groups = user.all_group_ids if not user._is_public() else False
        for channel in self:
            if channel.is_visible:
                continue
            if channel.visibility == "employees":
                channel.is_visible = is_internal
            elif channel.visibility == "groups" and user_groups:
                channel.is_visible = bool(
                    channel.sudo().visibility_group_ids & user_groups
                )
        return result

    @api.model
    def _search_is_visible(self, operator, value):
        domain = super()._search_is_visible(operator, value)
        user = self.env.user
        if domain is NotImplemented or user._is_public():
            return domain
        extra = [
            Domain("visibility", "=", "groups")
            & Domain("visibility_group_ids", "in", user.all_group_ids.ids)
        ]
        if user.has_group("base.group_user"):
            extra.append(Domain("visibility", "=", "employees"))
        return Domain.OR([domain, *extra])
