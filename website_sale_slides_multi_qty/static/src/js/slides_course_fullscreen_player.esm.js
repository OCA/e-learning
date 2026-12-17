import {fetchPublicWithKey, runAsMemberWhenKey} from "./public_key_access.esm";
import {WebsiteSlidesFullscreen} from "@website_slides/interactions/slides_course_fullscreen";
import {patch} from "@web/core/utils/patch";

patch(WebsiteSlidesFullscreen.prototype, {
    setup() {
        super.setup();
        this.isPublicWithKey = false;
        this.publicKeyReady = fetchPublicWithKey().then((isPublicWithKey) => {
            this.isPublicWithKey = isPublicWithKey;
        });
    },

    async changeSlide() {
        await this.publicKeyReady;
        return runAsMemberWhenKey(this.isPublicWithKey, () => super.changeSlide());
    },

    onSlideSetCompleted() {
        return runAsMemberWhenKey(this.isPublicWithKey, () =>
            super.onSlideSetCompleted()
        );
    },
});
