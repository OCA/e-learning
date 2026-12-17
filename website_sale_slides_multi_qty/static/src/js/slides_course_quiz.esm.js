import {fetchPublicWithKey, runAsMemberWhenKey} from "./public_key_access.esm";
import {WebsiteSlidesQuiz} from "@website_slides/interactions/slides_course_quiz";
import {patch} from "@web/core/utils/patch";

patch(WebsiteSlidesQuiz.prototype, {
    setup() {
        super.setup();
        this.isPublicWithKey = false;
    },

    async start() {
        this.isPublicWithKey = await fetchPublicWithKey();
        return runAsMemberWhenKey(this.isPublicWithKey, () => super.start());
    },

    renderValidationInfo() {
        return runAsMemberWhenKey(this.isPublicWithKey, () =>
            super.renderValidationInfo()
        );
    },

    renderJoinButton() {
        return runAsMemberWhenKey(this.isPublicWithKey, () => super.renderJoinButton());
    },
});
