# Copyright 2026 Graeme Gellatly <gdgellatly@gmail.com>
# License LGPL-3.0 or later (https://www.gnu.org/licenses/lgpl).
{
    "name": "eLearning: Internal Users and Group Visibility",
    "summary": "Restrict course visibility and self-enrollment to internal "
    "users or selected groups",
    "version": "19.0.1.0.0",
    "category": "Website/eLearning",
    "author": "Graeme Gellatly, Odoo Community Association (OCA)",
    "maintainers": ["gdgellatly"],
    "website": "https://github.com/OCA/e-learning",
    "license": "LGPL-3",
    "development_status": "Beta",
    "depends": ["website_slides"],
    "data": [
        "security/website_slides_security.xml",
        "views/slide_channel_views.xml",
    ],
    "installable": True,
}
