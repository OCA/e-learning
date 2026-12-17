import {rpc} from "@web/core/network/rpc";
import {session} from "@web/session";

export function fetchPublicWithKey() {
    return rpc("/slides/is_public_with_key", {})
        .then((data) => Boolean(data.is_public_with_key))
        .catch(() => false);
}

// A participant who joined with an access key is still the public user.
// The course treats that session as a member for quiz and completion.
export async function runAsMemberWhenKey(isPublicWithKey, run) {
    if (!isPublicWithKey) {
        return run();
    }
    const wasPublic = session.is_public;
    session.is_public = false;
    try {
        return await run();
    } finally {
        session.is_public = wasPublic;
    }
}
