# Plainspoken website

The public web pages for the Plainspoken: Autism, Explained app (home,
support, About), plus the corrected content files the app checks for.
GitHub Pages publishes this repository at https://plainspoken-app.github.io.

Plain HTML and CSS only: no scripts, cookies, web fonts, or analytics.

## Privacy policy

The one official privacy policy is **https://www.plainspokenautism.com/privacy**
(on Squarespace). Use that address in the App Store and Google Play listings,
in the app, and anywhere else a privacy link appears. `privacy.html` here only
sends visitors there.

Privacy changes are **no longer made in this repository**. When the app
starts storing or sending anything new, Claude writes the updated privacy text
as a paste-ready block, and Max puts it on the Squarespace page **before**
that app version is released.

Contact address everywhere: jeffrey@plainspokenautism.com.

## Content updates (`content/v1/`)

The app checks `https://plainspoken-app.github.io/content/v1/manifest.json`
at most once a day, so text and source corrections reach people without a
new app release. Each file is used only if its SHA-256 matches the manifest,
it reads as JSON, and the whole set passes the app's own content checks. A
change is used from the next time the app opens.

`content/v1/` holds **only** `manifest.json`, `changelog.json`, and the
content JSON files the app reads. Never code, audio, or video. The check
below blocks anything else.

`manifest.json` looks like this:

```json
{"contentVersion": 2, "minAppVersion": "1.0.0",
 "files": {"sources.json": "<sha256>", "changelog.json": "<sha256>", "...": "..."}}
```

`minAppVersion`: apps older than this skip the update and get the content in
their next release.

### Publishing a content fix

1. Make the change in `autism-app` as usual: a pull request that Max
   approves. It includes a new entry at the top of `changelog.json`
   (date, screen, title, one plain sentence).
2. In the same piece of work, open a second pull request **here** that copies
   the changed JSON files into `content/v1/`, raises `contentVersion` by 1,
   and updates each file's SHA-256. A script does all three; never type a
   hash by hand:

   ```sh
   python3 tools/publish_content.py ../autism-app sources.json changelog.json
   ```

3. Nothing reaches anyone until Max merges that second pull request.

Every app release also bundles the latest content, so new installs start
current.

### The check on every pull request

`.github/workflows/check-content.yml` runs `tools/check_content.py`, which
fails if `manifest.json` or `changelog.json` doesn't parse, a listed file is
missing or its SHA-256 doesn't match, `content/v1/` holds anything else, or
`contentVersion` didn't go up by exactly 1 when content changed (it must stay
the same when content didn't change). To make a failed check block merging,
turn on a rule in Settings > Rules (or Branches) for `main` that requires the
"Check content" status check.

## Custom domain later

Add a file named `CNAME` containing only the domain (for example
`www.example.com`), point the domain's DNS at GitHub Pages as in
[GitHub's custom domain guide](https://docs.github.com/en/pages/configuring-a-custom-domain-for-your-github-pages-site),
and turn on "Enforce HTTPS" in Settings > Pages. The app follows redirects,
so the content address keeps working.
