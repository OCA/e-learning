# Copyright 2026 Tiago Chaves
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl).

from odoo import Command
from odoo.http import Response
from odoo.tests import new_test_user

from odoo.addons.http_routing.tests.common import MockRequest
from odoo.addons.website_sale_slides_portal.controllers.portal import (
    CoursesCustomerPortal,
)
from odoo.addons.website_slides.tests import common


class TestPortalCourses(common.SlidesCase):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.buyer = new_test_user(
            cls.env,
            login="course_buyer",
            groups="base.group_portal",
        )
        cls.course_product = cls.env["product.product"].create(
            {
                "name": "Course Product",
                "type": "service",
                "service_tracking": "course",
                "list_price": 150,
                "invoice_policy": "order",
                "is_published": True,
            }
        )
        cls.channel.write({"enroll": "payment", "product_id": cls.course_product.id})
        sale_order = cls.env["sale.order"].create(
            {
                "partner_id": cls.buyer.partner_id.id,
                "order_line": [
                    Command.create(
                        {
                            "product_id": cls.course_product.id,
                            "product_uom_qty": 1,
                        }
                    )
                ],
            }
        )
        sale_order.action_confirm()
        cls.controller = CoursesCustomerPortal()
        cls.website = cls.env.ref("base.default_website")

    def test_buyer_course_counter_and_page(self):
        with MockRequest(
            self.env(user=self.buyer), website=self.website
        ) as http_request:
            captured = {}

            def _render(template, values=None, **kwargs):
                captured.update(values or {})
                return Response("")

            http_request.render = _render
            model_name, domain, access = self.controller._prepare_portal_counter_values(
                "courses_count"
            )
            self.assertEqual((model_name, access), ("slide.channel.partner", "sudo"))
            self.assertEqual(self.env[model_name].sudo().search_count(domain), 1)
            self.assertEqual(
                self.controller._prepare_portal_counter_values("unknown_count"),
                (False, False, False),
            )
            self.controller.portal_my_courses(sortby="missing")
            self.assertEqual(captured["sortby"], "date")
            self.assertEqual(captured["courses"].channel_id, self.channel)
            self.controller.portal_my_courses(sortby="name")
            self.assertEqual(captured["sortby"], "name")

    def test_user_without_courses(self):
        other = new_test_user(
            self.env,
            login="course_visitor",
            groups="base.group_portal",
        )
        with MockRequest(self.env(user=other), website=self.website) as http_request:
            captured = {}

            def _render(template, values=None, **kwargs):
                captured.update(values or {})
                return Response("")

            http_request.render = _render
            self.controller.portal_my_courses()
            self.assertFalse(captured["courses"])
