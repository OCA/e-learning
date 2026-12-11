# Copyright 2025 Binhex
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl).

from odoo.tests import tagged
from odoo.tools import mute_logger

from odoo.addons.website_slides.tests import common


@tagged("functional", "-at_install", "post_install")
class TestAttendeesCompletedTime(common.SlidesCase):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.env = cls.env(context=dict(cls.env.context, tracking_disable=True))

    @mute_logger("odoo.models")
    def test_channel_attendees_completed_time(self):
        channel_publisher = self.channel.with_user(self.user_officer)
        channel_publisher.enroll = "invite"
        channel_publisher._action_add_members(self.user_emp.partner_id)

        members = self.env["slide.channel.partner"].search(
            [("channel_id", "=", self.channel.id)]
        )
        member_emp = members.filtered(
            lambda m: m.partner_id == self.user_emp.partner_id
        )
        member_publisher = members.filtered(
            lambda m: m.partner_id == self.user_officer.partner_id
        )

        slides_emp = (self.slide | self.slide_2).with_user(self.user_emp)
        slides_emp.action_set_viewed()
        self.assertEqual(member_emp.completed_time, 0)

        slides_emp.action_mark_completed()
        slides_emp_completed_time = sum(slides_emp.mapped("completion_time"))
        self.assertEqual(member_emp.completed_time, slides_emp_completed_time)
        self.slide_3.with_user(self.user_emp)._action_mark_completed()
        slides_emp_completed_time += self.slide_3.completion_time
        self.assertEqual(member_emp.completed_time, slides_emp_completed_time)

        # The following tests should update the completed_time even for users
        # that have already completed the course

        self.slide_3.is_published = False
        slides_emp_completed_time -= self.slide_3.completion_time
        self.assertEqual(member_emp.completed_time, slides_emp_completed_time)
        self.slide_3.is_published = True
        self.slide_3.active = False
        self.assertEqual(member_emp.completed_time, slides_emp_completed_time)

        # Should update completed_time when slide is marked as completed

        self.assertEqual(member_publisher.completed_time, 0)
        self.slide.with_user(self.user_officer).action_mark_completed()
        slides_publisher_completed_time = self.slide.completion_time
        self.assertEqual(
            member_publisher.completed_time, slides_publisher_completed_time
        )

        # Archiving a slide unpublishes it (core 19.0+). Unarchiving does not
        # republish, so completed_time stays excluded until the slide is published.
        self.slide_3.active = True
        self.assertFalse(self.slide_3.is_published)
        self.assertEqual(member_emp.completed_time, slides_emp_completed_time)
        self.slide_3.is_published = True
        slides_emp_completed_time += self.slide_3.completion_time
        self.assertEqual(member_emp.completed_time, slides_emp_completed_time)
        self.assertEqual(
            member_publisher.completed_time, slides_publisher_completed_time
        )

        # Shouln't update completed_time when a new published slide is created
        self.slide_4 = self.slide_3.copy({"is_published": True, "question_ids": []})
        self.assertEqual(member_emp.completed_time, slides_emp_completed_time)
        self.assertEqual(
            member_publisher.completed_time, slides_publisher_completed_time
        )

        # Shouldn't update completed_time when slide is (un)published
        self.slide_4.is_published = False
        self.assertEqual(member_emp.completed_time, slides_emp_completed_time)
        self.assertEqual(
            member_publisher.completed_time, slides_publisher_completed_time
        )
        self.slide_4.is_published = True

        # Should update completed_time when a already_completed slide is unlinked
        slides_publisher_completed_time += self.slide_4.completion_time
        self.slide_4.with_user(self.user_officer).action_mark_completed()
        self.assertEqual(
            member_publisher.completed_time, slides_publisher_completed_time
        )
        slides_publisher_completed_time -= self.slide_4.completion_time
        self.slide_4.with_user(self.user_manager).unlink()
        self.assertEqual(member_emp.completed_time, slides_emp_completed_time)
        self.assertEqual(
            member_publisher.completed_time, slides_publisher_completed_time
        )

        # Should update completed_time when slide is marked as uncompleted
        slides_publisher_completed_time -= self.slide.completion_time
        slide_publisher = self.slide.with_user(self.user_officer)
        slide_publisher.action_mark_uncompleted()
        self.assertEqual(
            member_publisher.completed_time, slides_publisher_completed_time
        )
        self.assertEqual(member_emp.completed_time, slides_emp_completed_time)
