# Copyright 2026 Graeme Gellatly <gdgellatly@gmail.com>
# License LGPL-3.0 or later (https://www.gnu.org/licenses/lgpl).

from odoo.exceptions import AccessError, ValidationError
from odoo.tests import tagged

from odoo.addons.base.tests.common import BaseCommon
from odoo.addons.mail.tests.common import mail_new_test_user


@tagged("post_install", "-at_install")
class TestVisibilityGroups(BaseCommon):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.group_team = cls.env["res.groups"].create({"name": "Warehouse Team"})
        cls.group_lead = cls.env["res.groups"].create(
            {"name": "Warehouse Lead", "implied_ids": [(4, cls.group_team.id)]}
        )
        cls.user_in_group = mail_new_test_user(
            cls.env,
            email="team-vis@example.com",
            groups="base.group_user",
            login="team_vis",
            name="Team Member",
        )
        cls.user_in_group.group_ids = [(4, cls.group_team.id)]
        cls.user_lead = mail_new_test_user(
            cls.env,
            email="lead-vis@example.com",
            groups="base.group_user",
            login="lead_vis",
            name="Team Lead",
        )
        cls.user_lead.group_ids = [(4, cls.group_lead.id)]
        cls.user_outside = mail_new_test_user(
            cls.env,
            email="outside-vis@example.com",
            groups="base.group_user",
            login="outside_vis",
            name="Other Employee",
        )
        cls.user_portal = mail_new_test_user(
            cls.env,
            email="portal-team-vis@example.com",
            groups="base.group_portal",
            login="portal_team_vis",
            name="Portal Team Member",
        )
        cls.user_portal.group_ids = [(4, cls.group_team.id)]
        cls.channel = cls.env["slide.channel"].create(
            {
                "name": "Forklift Training",
                "enroll": "public",
                "visibility": "groups",
                "visibility_group_ids": [(6, 0, cls.group_team.ids)],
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

    def _assert_can_see_and_join(self, user):
        Channel = self.env["slide.channel"].with_user(user)
        Slide = self.env["slide.slide"].with_user(user)
        channel = Channel.browse(self.channel.id)
        self.assertTrue(channel.is_visible)
        self.assertIn(self.channel, Channel.search([("is_visible", "in", [True])]))
        self.assertTrue(Slide.search([("id", "=", self.preview.id)]))
        self.assertFalse(Slide.search([("id", "=", self.full.id)]))
        self.assertTrue(channel._action_add_members(user.partner_id))
        self.assertTrue(Slide.search([("id", "=", self.full.id)]))

    def test_group_member_sees_and_joins(self):
        self._assert_can_see_and_join(self.user_in_group)

    def test_implied_group_member_sees_and_joins(self):
        self._assert_can_see_and_join(self.user_lead)

    def test_portal_group_member_sees_and_joins(self):
        self._assert_can_see_and_join(self.user_portal)

    def test_user_outside_group_cannot_see_or_join(self):
        Channel = self.env["slide.channel"].with_user(self.user_outside)
        self.assertFalse(Channel.search([("id", "=", self.channel.id)]))
        self.assertNotIn(self.channel, Channel.search([("is_visible", "in", [True])]))
        self.assertFalse(
            self.env["slide.slide"]
            .with_user(self.user_outside)
            .search([("id", "=", self.preview.id)])
        )
        with self.assertRaises(AccessError):
            Channel.browse(self.channel.id)._action_add_members(
                self.user_outside.partner_id
            )

    def test_groups_required(self):
        with self.assertRaises(ValidationError):
            self.channel.visibility_group_ids = [(5, 0, 0)]

    def test_uninstall_fallback_is_attendees_only(self):
        field = self.env["slide.channel"]._fields["visibility"]
        field.ondelete["groups"](self.channel)
        self.assertEqual(self.channel.visibility, "members")
        self.assertEqual(self.channel.enroll, "invite")
