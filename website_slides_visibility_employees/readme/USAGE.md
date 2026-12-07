1. Install **eLearning: Internal Users and Group Visibility**.
2. Open the course and set **Show Course To** to **Internal Users**, or to
   **Selected Groups** and fill in **Visible to Groups**.
3. Set **Enroll Policy** to **Open** if users should self-join, or
   **On Invitation** / auto-enroll groups if you prefer controlled enrollment.
4. Publish the course.

Users who qualify see it under `/slides` and can join when Open. Everyone
else does not see it in listings or via direct URL (unless already invited
or enrolled).

**Visible to Groups** controls who can see and choose to join the course.
It is different from **Auto Enroll Groups**, which enrolls every member of
those groups automatically.

Inviting a user still grants them access: an invited user outside the
allowed audience can open the course and enroll, as with any
invitation-based course. Only invite such users if they should take it.

If this module is uninstalled, Internal Users and Selected Groups courses
fall back to **Course Attendees** visibility with **On Invitation**
enrollment, so they are never exposed more widely.
