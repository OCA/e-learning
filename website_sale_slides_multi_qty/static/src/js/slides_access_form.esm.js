import {Interaction} from "@web/public/interaction";
import {registry} from "@web/core/registry";

export class WebsiteSaleSlidesMultiQtyAccessForm extends Interaction {
    static selector = 'form[action="/slides/channel/join_with_id"]';

    dynamicContent = {
        "#toggle_key_access": {"t-on-click": this.onToggleKeyAccess},
    };

    onToggleKeyAccess() {
        for (const inputId of [
            "slide_channel_partner_name",
            "slide_channel_partner_email",
            "slide_channel_partner_phone",
        ]) {
            const input = this.el.querySelector(`#${inputId}`);
            input.classList.add("d-none");
            input.required = false;
        }
        this.el.querySelector("#terms_and_conditions").classList.add("d-none");
        this.el.querySelector("#accept_terms").required = false;
        this.el.querySelector("#toggle_key_access").classList.add("d-none");
    }
}

registry
    .category("public.interactions")
    .add(
        "website_sale_slides_multi_qty.access_form",
        WebsiteSaleSlidesMultiQtyAccessForm
    );
