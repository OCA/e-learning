# Copyright 2026 Graeme Gellatly <gdgellatly@gmail.com>
# License LGPL-3.0 or later (https://www.gnu.org/licenses/lgpl).

from odoo.exceptions import AccessError
from odoo.tests import tagged

from odoo.addons.base.tests.common import BaseCommon
from odoo.addons.mail.tests.common import mail_new_test_user


@tagged("post_install", "-at_install")
class TestVisibilityEmployees(BaseCommon):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.user_emp = mail_new_test_user(
            cls.env,
            email="emp-vis@example.com",
            groups="base.group_user",
            login="emp_vis",
            name="Employee Visibility",
        )
        cls.user_portal = mail_new_test_user(
            cls.env,
            email="portal-vis@example.com",
            groups="base.group_portal",
            login="portal_vis",
            name="Portal Visibility",
        )
        cls.channel = cls.env["slide.channel"].create(
            {
                "name": "Staff Training",
                "enroll": "public",
                "visibility": "employees",
                "is_published": True,
            }
        )
        cls.preview = cls.env["slide.slide"].create(
            {
                "name": "Preview Lesson",
                "channel_id": cls.channel.id,
                "slide_category": "document",
                "is_published": True,
                "is_preview": True,
            }
        )
        cls.full = cls.env["slide.slide"].create(
            {
                "name": "Full Lesson",
                "channel_id": cls.channel.id,
                "slide_category": "document",
                "is_published": True,
                "is_preview": False,
            }
        )

    def test_internal_user_sees_and_joins(self):
        Channel = self.env["slide.channel"].with_user(self.user_emp)
        channel = Channel.search([("id", "=", self.channel.id)])
        self.assertEqual(channel, self.channel)
        self.assertTrue(channel.is_visible)
        self.assertIn(self.channel, Channel.search([("is_visible", "in", [True])]))
        self.assertTrue(
            self.env["slide.slide"]
            .with_user(self.user_emp)
            .search([("id", "=", self.preview.id)])
        )
        self.assertFalse(
            self.env["slide.slide"]
            .with_user(self.user_emp)
            .search([("id", "=", self.full.id)]),
            "Non-preview lessons stay hidden until the employee enrolls",
        )
        self.assertTrue(channel._action_add_members(self.user_emp.partner_id))
        self.assertTrue(channel.is_member)
        self.assertTrue(
            self.env["slide.slide"]
            .with_user(self.user_emp)
            .search([("id", "=", self.full.id)])
        )

    def test_portal_user_cannot_see_or_join(self):
        Channel = self.env["slide.channel"].with_user(self.user_portal)
        self.assertFalse(Channel.search([("id", "=", self.channel.id)]))
        self.assertNotIn(
            self.channel,
            Channel.search([("is_visible", "in", [True])]),
        )
        self.assertFalse(
            self.env["slide.slide"]
            .with_user(self.user_portal)
            .search([("id", "=", self.preview.id)])
        )
        with self.assertRaises(AccessError):
            Channel.browse(self.channel.id)._action_add_members(
                self.user_portal.partner_id
            )
        self.assertFalse(
            self.env["slide.channel.partner"]
            .sudo()
            .search(
                [
                    ("channel_id", "=", self.channel.id),
                    ("partner_id", "=", self.user_portal.partner_id.id),
                ]
            )
        )

    def test_uninstall_fallback_is_attendees_only(self):
        field = self.env["slide.channel"]._fields["visibility"]
        field.ondelete["employees"](self.channel)
        self.assertEqual(self.channel.visibility, "members")
        self.assertEqual(self.channel.enroll, "invite")
