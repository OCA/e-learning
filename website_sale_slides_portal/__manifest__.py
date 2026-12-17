# Copyright 2025 Tecnativa - Pilar Vargas
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).
{
    "name": "Website Sale Slides Portal",
    "summary": "Display of purchased courses and participation in portal",
    "version": "20.0.1.0.0",
    "category": "Website/eLearning",
    "author": "Tecnativa, Odoo Community Association (OCA)",
    "website": "https://github.com/OCA/e-learning",
    "license": "AGPL-3",
    "depends": ["portal", "website_sale_slides_multi_qty"],
    "data": [
        "data/portal_entry_data.xml",
        "views/portal_templates.xml",
    ],
    "assets": {
        "web.assets_frontend": [
            "website_sale_slides_portal/static/src/js/portal_courses.esm.js",
        ],
    },
}
