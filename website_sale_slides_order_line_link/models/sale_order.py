# Copyright 2025-2026 Tecnativa - Pilar Vargas
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo import fields, models


class SaleOrder(models.Model):
    _inherit = "sale.order"

    def _action_confirm(self):
        channels = self.env["slide.channel"].search(
            [
                ("product_id", "in", self.order_line.product_id.ids),
                ("enroll", "=", "payment"),
            ]
        )
        course_product_ids = set(channels.product_id.ids)
        course_lines = self.order_line.filtered(
            lambda line, product_ids=course_product_ids: (
                line.product_id.id in product_ids
            )
        )
        if course_lines:
            result = super(
                SaleOrder, self.with_context(course_sale_order_lines=course_lines)
            )._action_confirm()
        else:
            result = super()._action_confirm()
        # create() links the line from a superuser environment. Repeat the
        # link on the sale line so this environment stores it.
        for line in course_lines:
            participations = (
                self.env["slide.channel.partner"]
                .sudo()
                .search(
                    [
                        ("channel_id.product_id", "=", line.product_id.id),
                        ("partner_id", "=", line.order_id.partner_id.id),
                    ]
                )
            )
            participation = participations.filtered(
                lambda item, sale_line=line: sale_line in item.sale_order_line_ids
            )[:1]
            if not participation:
                participation = participations[:1]
            # The superuser link can sit in the cache without being stored.
            line.invalidate_recordset(["slide_channel_partner_id"])
            if participation and line.slide_channel_partner_id != participation:
                line.slide_channel_partner_id = participation.id
        if course_lines:
            self.env.flush_all()
            self.env["slide.channel.partner"].invalidate_model(["sale_order_line_ids"])
        return result


class SaleOrderLine(models.Model):
    _inherit = "sale.order.line"

    slide_channel_partner_id = fields.Many2one(
        comodel_name="slide.channel.partner",
        copy=False,
    )
