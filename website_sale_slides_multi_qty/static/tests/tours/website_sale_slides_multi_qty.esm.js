// Copyright 2025 Tecnativa - Pilar Vargas
/* License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl). */

import * as tourUtils from "@website_sale/js/tours/tour_utils";

import {registry} from "@web/core/registry";

registry.category("web_tour.tours").add("website_sale_slides_order_line_multi_qty", {
    url: "/slides",
    steps: () => [
        {
            content: "Open the course",
            trigger: 'a:contains("Test Channel")',
            run: "click",
            expectUnloadPage: true,
        },
        {
            content: "Add the course to the cart",
            trigger: 'button[name="add_to_cart"]',
            run: "click",
        },
        {
            content: "Wait for the first course to be added",
            trigger: "a sup.my_cart_quantity:text(1)",
        },
        {
            content: "Add another course to the cart",
            trigger: 'button[name="add_to_cart"]',
            run: "click",
        },
        {
            content: "Wait for the second course to be added",
            trigger: "a sup.my_cart_quantity:text(2)",
        },
        {
            content: "Add one more course to the cart",
            trigger: 'button[name="add_to_cart"]',
            run: "click",
        },
        tourUtils.goToCart({quantity: 3}),
        tourUtils.goToCheckout(),
    ],
});
