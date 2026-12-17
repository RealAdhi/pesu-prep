# Collecting material from PESU Academy

## Browser
- Use whichever of the user's browsers is available: Claude in Chrome if connected (it has the user's
  sign-in), otherwise the built-in browser in the Claude desktop app. Load that browser's skill first
  (anthropic-skills:chrome-browser or anthropic-skills:built-in-browser) and follow it.
- If no browser is available, say so in one line, skip this phase, and build from local material only.

## Sign-in — the user does it
- Open the PESU Academy site (the user's portal; ask for the URL if the session has none on record).
- If it shows a login page, ask the user to sign in themselves (or use the browser's sign-in request
  tool if one exists, which lets them type into a card). Never ask for, read, or type the password,
  SRN password or OTP. Wait until the dashboard is visible.

## Navigation
1. My Courses → the course the user named (match by course code, e.g. UE24CS343AB1, or name).
2. The course page lists units; each unit has content-type tabs such as **Slides, Notes, Assignments,
   Question Bank, Q&A, FAQs, MCQs, References**.
3. For every in-scope unit (see exam-patterns.md), collect: Slides, Notes, Question Bank, Q&A,
   Assignments, FAQs, MCQs. **Skip References.**
4. Downloadable items: click download; files land in the user's Downloads folder.
5. MCQs and FAQs are often rendered on the page instead of as files: read them with the page-text
   tool and save each as markdown in `<course>/_raw/pesu/text/U<n>_<type>.md` (question, options,
   marked answer if shown). Scroll / paginate until the list ends.
6. Keep a checklist (unit × tab → done / empty / failed). Never stop silently: report gaps at the end.

## Moving downloads (copy, never move)
- Ask once for access to the Downloads folder (device_request_folder_access, read-only is enough).
- Note the time you started; take only files modified after it whose names/contents match the course.
- **Copy** them into `<course>/_raw/pesu/` (keep the original names, add a unit prefix if missing).
  Leave the Downloads copies untouched.
- If a file looks like it belongs to another course, leave it and mention it.

## Things not to do
- Don't submit, upload, mark attendance, or click anything that changes state on the portal.
- Don't open other students' data or any page outside the course.
- Don't download the same item twice; check the checklist first.
