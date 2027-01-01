<!-- https://developers.home-assistant.io/docs/add-ons/presentation#keeping-a-changelog -->

## 2027.01.0

- Bundle skill `v2027.01.1`: move runtime settings to a dedicated page so APL changes are separate from skill deployment, improve audiobook matching and German episode number parsing, restore the German free music dialog and audiobook suggestions, and fix the Alexa help response.

## 2026.12.5

- Bundle skill `v2026.12.8` and enable APL by default for new installations. Existing installations retain their configured APL setting.
- The opt-in `APL_VIDEO_PLAYBACK=1` path keeps the full-screen Echo Show display visible during playback, with library track timing and radio artwork, track metadata, and a single animated progress bar. For the stream reset reported in [#118](https://github.com/timlaing/music-assistant-alexa-api/issues/118), use the documented streaming-safe proxy settings when proxying Music Assistant streams.

## 2026.12.4

- Update the bundled cosign-signed skill image to `v2026.12.7`: Echo Show now keeps the APL session open on play so artwork and metadata refresh while streaming and on track changes (#203), flow-mode tracks get a determinate timing slider with prev/next controls instead of being treated as live streams (#202), and missing track timing from Music Assistant is recovered by querying the MA API (#204).
- Paginate the invocations page and cap the rendered window at 100 entries; align release-drafter with CalVer.
- Remove the stale warning about the APL `Video` path from earlier releases: audio now streams via `AudioPlayer.Play` alongside APL `RenderDocument`.

## 2026.12.3

- Update the bundled cosign-signed skill image to `v2026.12.6`: APL audio now streams via `AudioPlayer.Play` alongside `RenderDocument`, one-shot Music Assistant streams are probed with `HEAD` to avoid resetting active flows, per-device metadata signatures fix APL refresh, and stream/artwork URLs are normalized consistently.
- Adopt the Waitress server and upstream auth hardening, resolve seven GitHub security alerts, and exclude upstream `orjson` from CI and dev installs.
- Documentation: clarify that the UI-selected skill ID restricts the endpoint (#138) and add streaming-safe NGINX proxy settings for Music Assistant stream routes (#137).
- The APL `Video` path can still drop Music Assistant's unbounded live MP3 flow stream on some Echo Show devices (#118); leave **Show artwork and controls on Echo Show** off unless testing APL.

## 2026.12.2

- Update the bundled cosign-signed skill image to `v2026.12.5` (#114, #119): Echo Show now-playing metadata via `AudioItemMetadata` and the `es-US` locale are included alongside the latest APL and voice-model fixes.
- APL artwork improvements: drive the now-playing slider from Music Assistant track timing, preserve external HTTPS artwork hosts during URL normalization, blur and dim background artwork for text legibility, and clear cover/background images when no artwork is available.
- Restore full English voice-search interaction models and handle null or non-dict `nameByLocale` values cleanly; document per-device Music Assistant user routing and audiobook voice playback.
- The APL `Video` path still drops Music Assistant's unbounded live MP3 flow stream on some Echo Show devices (#118); leave **Show artwork and controls on Echo Show** off unless testing APL.

## 2026.12.1

- Update the bundled cosign-signed skill image to `v2026.12.3` (#119, #118): Echo Show now displays native now-playing metadata (title, artist/album, cover artwork) via `AudioItemMetadata` on `AudioPlayer.Play` with APL off, and the Music Assistant 2.11 live-page stream and transport-control contract is restored.
- Add opt-in HTTPS artwork proxy via the skill, configurable Alexa invocation name, and deployed skill ID reporting.
- Trim and validate `api_username` to prevent leading-whitespace HTTP 401 errors, and fix `HELP_MSG` formatting and Alexa+ accounts.
- The APL `Video` path still drops Music Assistant's unbounded live MP3 flow stream on some Echo Show devices (#118); leave **Show artwork and controls on Echo Show** off unless testing APL.

## 2026.12.0

- The bundled skill moves to the cosign-signed `ghcr.io/timlaing/music-assistant-skill:v2026.12.0` image, and the add-on adopts the same calendar version so a matching add-on/skill pair is obvious.
- English voice control: the en-AU, en-CA, en-GB and en-IN interaction models now include the en-US voice-control intents while keeping each locale's extra samples; utterances that mapped to two intents were removed (skill #96).
- Music search asks the Music Assistant library first and only falls back to online providers when nothing matches, so a slow or rate-limited provider no longer times out local tracks.
- Plain song requests no longer build an automatic radio mix, so playback starts without waiting on mix generation.
- Pause and Stop answer Alexa immediately instead of waiting for the Music Assistant round trip.
- The skill fails fast when the public OAuth callback cannot reach the add-on (add-on #92).
- Documentation accuracy follow-up to #111: use the Setup page's actual control labels, add the missing `/single/` stream route to the proxy table, clarify that Bot Fight Mode is zone-wide (a WAF skip rule does not bypass it), and stop presenting Music Assistant's API port 8095 as part of the public audio requirement.

## 1.3.12

- Serve every response with `Connection: close` (gunicorn `keepalive = 0`) so clients never reuse a pooled keep-alive connection the add-on has already closed. This removes the remaining add-on-facing first-attempt `Server disconnected` playback failures in #55; the 1.3.6 keepalive raise narrowed the race but did not eliminate it. Music Assistant's own retry of the push ships in MA 2.11 ([server#8697](https://github.com/music-assistant/server/pull/8697)). The `players/cmd/play_pause` variant goes to Amazon via alexapy and is unaffected.
- The bundled skill remains at `v1.6.10`; no skill redeployment is required for this release.

## 1.3.11

- Add `/single/` audio-stream routing to the example NGINX Home Assistant SSL proxy configuration, addressing HTTP 404 responses for Music Assistant's single-player stream URLs (#100). Existing proxy installations must apply the updated example configuration; updating the add-on does not change your proxy configuration automatically.
- Document the Nabu Casa public-endpoint limitation and the supported public skill/audio routing setup (#93).
- Maintenance: improve CodeRabbit review and Dependabot auto-merge automation, pin the Dependabot metadata action, and update SonarQube scan and cosign installer actions (#94–#99).
- The bundled skill remains at `v1.6.10`; no skill redeployment is required for this release.

## 1.3.10

- Update the bundled skill to the cosign-signed `v1.6.10` image.
- Fix SonarQube quality gate issues: eliminate duplicate strings, reduce cognitive complexity, remove unused code, validate request_id for security

## 1.3.9

- Update the bundled skill to the cosign-signed `v1.6.9` image.
- Fix external check-host.net badge merge bug: per-endpoint results now merge correctly so all three badges upgrade to green when external verification passes.

## 1.3.9-beta.9

- **Beta — for testing only.** Update the bundled skill to the cosign-signed `v1.6.9` image.
- Fix external check-host.net badge merge bug: per-endpoint results now merge correctly so all three badges upgrade to green when external verification passes

## 1.3.9-beta.8

- **Beta — for testing only.** Update the bundled skill to the cosign-signed `v1.6.8` image.
- Fix external check-host.net result parsing with endpoint labels so badges properly upgrade to green when external verification passes
- Remove 'Nodes' column from results table to prevent wrapping

## 1.3.9-beta.7

- **Beta — for testing only.** Update the bundled skill to the cosign-signed `v1.6.7` image.
- External check-host.net result overrides local reachability: when external verification passes, local results upgrade from "warning" to "reachable" (green badges), split-horizon note removed, summary banner shows "External path check passed" (green).

## 1.3.9-beta.6

- **Beta — for testing only.** Update the bundled skill to the cosign-signed `v1.6.6` image.
- Compact check-host.net results table with aggregation: shows total/passed/failed nodes, HTTP codes, and latency stats (avg/min/max ms) per endpoint
- Fix 'OK' dot issue in results table
- Show success banner when all endpoints pass all vantage points

## 1.3.9-beta.5

- **Beta — for testing only.** Update the bundled skill to the cosign-signed `v1.6.5` image.
- Fix check-host.net result parsing: handle `None` node_data when checks are still pending. This allows the "Test public path (external)" button to show results in the table once checks complete.

## 1.3.9-beta.4

- **Beta — for testing only.** Update the bundled skill to the cosign-signed `v1.6.4` image.
- Fix check-host.net integration: the /status/check-host/start endpoint now correctly passes MA_HOSTNAME to public_base(), resolving the TypeError that prevented external checks from starting.

## 1.3.9-beta.3

- **Beta — for testing only.** Update the bundled skill to the cosign-signed `v1.6.3` image.
- Improved check-host.net external public path verification: detailed error messages (timeout, connection error, HTTP error) are now shown in the UI instead of generic failures.

## 1.3.9-beta.2

- **Beta — for testing only.** Update the bundled skill to the cosign-signed `v1.6.2` image.
- Add check-host.net external public path verification: a new "Test public path (external)" button in the status UI triggers multi-vantage-point checks via check-host.net for the three core endpoints (Skill endpoint, Stream host, Public audio delivery). This verifies the true public path that an Echo would use, independent of local split-horizon DNS. Includes disclaimer that this uses an external service.

## 1.3.9-beta.1

- **Beta — for testing only.** Update the bundled skill to the cosign-signed `v1.6.1` image.
- Fix reachability checks against name-based reverse proxies: the pinned probe was sending `Host: <ip>` instead of the real hostname, causing all three core checks (Skill endpoint, Stream host, Public audio delivery) to report "DNS lookup or connection failed" on split-horizon setups (skill v1.6.1).

## 1.3.8

- The bundled skill moves to `ghcr.io/timlaing/music-assistant-skill:v1.6.0` (cosign-signed). The status page gains an **MA to Amazon channel** check (V13) that catches a dead Music Assistant → Amazon session: MA pushes the stream to the skill but its Alexa provider can no longer ask Amazon to start playback, so MA-initiated play and volume control silently fail while every other check stays green (#86). V13 correlates the pushed stream with the Echo's own playback reports — a fresh push that its player never reports as current becomes a warning pointing at re-authenticating Music Assistant's Alexa provider with Amazon, which is separate from this add-on's **Connect to Amazon** step. An idle Echo does not warn: a stale or absent push reports Unknown instead.
- The **Music Assistant API URL** and **access token** now have their own **Music Assistant control API** section on **Application settings** instead of sitting behind **Advanced connection settings**, with helper text naming what they unlock: the Alexa provider, Now playing and Alexa players status checks, the player picker on Devices, voice pause/resume/stop routed to Music Assistant, and stale one-shot stream recovery (skill PR #55, fixes #87).
- The V1–V12 Music Assistant channel checks probe the configured skill endpoint with its path prefix, so a prefixed deployment is no longer judged by the bare host where another service (for example the Music Assistant stream server) answers (skill PRs #51, #52, fixes skill issues #47 and #49).
- The Current audio check verifies real bytes and HTTP 405 counts as reachable for the Stream host check on Home Assistant roots that only accept GET (skill PR #50, fixes skill issue #48).
- Localized responses keep empty messages empty instead of substituting a fallback (skill PR #57).

## 1.3.7

- The bundled skill moves to `ghcr.io/timlaing/music-assistant-skill:v1.5.0` (cosign-signed). **Upgrading changes the invocation name in every locale to `music assistant`** — relearn the launch phrase after deploying, and redeploy from **Skill setup → Review settings → Deploy approved settings** if the deployed model still uses an older name (skill issue #71). The status page gains an **Invocation name** check (V12) that compares the deployed name against Music Assistant's start command for the configured locale.
- Spoken music selection and queue commands: ask for a song, artist, album, playlist, radio station or favourites; queue, shuffle, insert next and favourite the current track; and hear what is playing, next and previous (skill PR #38). Requires the Music Assistant control API URL and token; `en-US` only, other locales unchanged.
- Playback position: the add-on serves `GET /alexa/playback-state?player_id=…` behind the API credentials, reporting where each Echo really is so Music Assistant's Alexa player no longer drifts ahead of the device with every voice command (skill PR #38). Pairs with Music Assistant server change music-assistant/server#7143.
- Only requests from the deployed skill are accepted: the endpoint rejects correctly-signed requests from any other Alexa skill with the same endpoint, and fails closed until a deployment has been verified (skill PR #36).
- Package verification accepts Amazon skill exports that omit the optional `skill-package/` wrapper (skill PR #37).
- Give each Echo the stream pushed for its own player: with several Echos on separate queues, stale-stream recovery and the APL metadata refresh no longer pick up another player's stream (skill PR #41, fixes skill issue #33).
- Choose the Music Assistant player from a list on the Devices page: a dropdown of Music Assistant's own players labelled by display name, with validation of saved ids and free text as a fallback when Music Assistant is unreachable (skill PR #42).
- A diagnostics download and read-only Music Assistant channel verification (checks V1–V11) are available from the status page for the "skill answers but the Echo stays silent" reports (#40, #71).
- Redesigned setup UI: a four-step wizard with global navigation and eight views on a shared page shell (skill PRs #32, #34). The public skill endpoint is now collected on **Application settings**, before the step that displays the Amazon callback URL derived from it (skill PR #39).
- Consistent field styling across setup and simulator pages, HTTP response statuses in the Invocations tables, and Echo playback state updated from accepted device callbacks (skill PR #40).
- The Stream host HEAD check treats HTTP 405 as reachable for Home Assistant roots that only accept GET.
- Troubleshooting documentation: the Alexa locale must match the locale registered to the Echo devices, the Amazon callback URL follows the public skill endpoint, the reverse-proxy `trusted_proxies` ranges one setup needed, and an ordered "skill answers but the Echo stays silent" sequence including the invocation-name failure class (#72, #76).

## 1.3.7-beta.5

- **Beta — for testing only.** Update the bundled skill to the cosign-signed `v1.5.0-beta.3` image.
- Give each Echo the stream pushed for its own player: with several Echos on separate queues, stale-stream recovery and the APL metadata refresh no longer pick up another player's stream, so the wrong queue no longer starts playing and another Echo's track no longer appears on this one's card (skill PR #41, fixes skill issue #33).
- Choose the Music Assistant player from a list on the Devices page: the player field becomes a dropdown of Music Assistant's own players labelled by display name, a saved id Music Assistant no longer reports is kept, an id that is not a listed player is rejected with the previous mapping untouched, and the free-text field remains as a fallback when Music Assistant is unreachable (skill PR #42). The long Alexa device id now truncates instead of stretching the card grid.

## 1.3.7-beta.4

- **Beta — for testing only.** Update the bundled skill to the cosign-signed `v1.5.0-beta.2` image.
- Use consistent field styling across setup and simulator pages.
- Show recorded HTTP response statuses in the Invocations desktop table and mobile cards; malformed log entries remain readable.
- Update Echo playback from accepted device callbacks, showing the last reported state, device and time. Simulator requests are excluded, and callback timestamps prevent delayed events from replacing newer playback states.
- Treat HTTP 405 as reachable for the Stream host HEAD check, supporting Home Assistant roots that only accept GET. Skill and audio checks retain their stricter response checks.
- Clarify that Echo Show track metadata appears in Metadata diagnostics.

## 1.3.7-beta.3

- **Beta — for testing only.** The bundled skill moves to `ghcr.io/timlaing/music-assistant-skill:v1.5.0-beta.1` (cosign-signed).
- Spoken music selection and queue commands: ask for a song, artist, album, playlist, radio station or favourites; queue, shuffle, insert next and favourite the current track; and hear what is playing, next and previous (skill PR #38). Requires the Music Assistant control API URL and token for library and favourites changes. `en-US` only; other locales are unchanged.
- Playback position: the add-on now serves `GET /alexa/playback-state?player_id=…` behind the API credentials, reporting where each Echo really is so Music Assistant's Alexa player no longer drifts ahead of the device with every voice command (skill PR #38). Pairs with Music Assistant server change music-assistant/server#7143.
- Package verification accepts Amazon exports that omit the optional `skill-package/` wrapper, fixing the deployment failure reported against 1.3.7-beta.2 where every member path differed and the whole package was rejected as a mismatch (skill PR #37).
- Only requests from the deployed skill are accepted: the endpoint rejects correctly-signed requests from any other Alexa skill with the same endpoint, and fails closed until a deployment has been verified (skill PR #36).
- A diagnostics download and read-only Music Assistant channel verification (checks V1–V11) are available from the status page, for the "skill answers but the Echo stays silent" reports in #40 and #71 (skill PR #35).
- Setup now collects the public skill endpoint on **Application settings**, before the step that displays the Amazon callback URL derived from it. The callback URL is derived from the skill endpoint rather than the audio URL, and step 3 no longer collects a value that could silently override an endpoint already registered with Amazon (skill PR #39, addressing points 3 and 4 of @Rob-SBT's report in #40).
- Document the #40 setup findings: the Alexa locale must match the locale registered to the Echo devices, the Amazon callback URL follows the public skill endpoint, the reverse-proxy `trusted_proxies` ranges one setup needed, and a troubleshooting sequence for "the skill answers but the Echo stays silent" (#72).

## 1.3.7-beta.2

- **Beta — for testing only.** The bundled skill moves to `ghcr.io/timlaing/music-assistant-skill:v1.4.2-beta.2` (cosign-signed), which lands the redesigned web UI: eight views on a shared page shell, static assets served from `/assets` with per-use revalidation, and an error fallback on the Devices page that keeps device mapping available (skill PR #34).

## 1.3.7-beta.1

- **Beta — for testing only.** The bundled skill moves to `ghcr.io/timlaing/music-assistant-skill:v1.4.2-beta.1` (cosign-signed), which restructures the skill's setup UI into a four-step wizard with global navigation and adds a test-audio player on the reachability page (skill PR #32).
- Maintenance: CI cosign-verifies the pinned skill image signature before checking out the skill repository to run its test suite (#68).

## 1.3.6

- The bundled skill moves to `ghcr.io/timlaing/music-assistant-skill:v1.4.1` (cosign-signed), which carries the runtime modernization (Ubuntu 26.04, Python 3.14, Node 26) and the skill fix for stale one-shot flow-stream URLs: after an idle period the skill now validates the stored stream URL, asks Music Assistant to resume the player and plays the pushed replacement URL instead of serving a 404 to Alexa (skill PR #31, addressing the playback failures reported in #40).
- Raise the gunicorn keepalive so it outlives client connection pools, fixing the first-attempt `Server disconnected` playback failures on the add-on-facing half of #55 (the `players/cmd/play_pause` path is MA-side via alexapy and is not addressed here).
- Document an NGINX Home Assistant SSL proxy example configuration (#60).
- Maintenance: CI and Sonar analysis run on Python 3.14 (#63); gunicorn.conf.py is excluded from Sonar coverage and remaining coverage exclusions passed as inline scanner args (#64, #65).

Validated as 1.3.6-beta.1 before this release.

## 1.3.5

- Update the bundled skill to 1.3.5: package verification now **validates** icon URIs instead of excluding them — a locale's `smallIconUri`/`largeIconUri` equal to the configured artwork or to Amazon's own materialized `file://assets/images/…` form passes, while a foreign URL, a cross-locale path or a missing key still fails — and stores Amazon's one-time re-encoded icon artwork (`assets/images/*IconUri.png`) into the approved package so the byte comparison never fails on it again. Verified with a full deployment against the live Amazon service; every non-artwork file keeps byte-for-byte verification. Fixes the remaining "Amazon's exported package differs from the approved deployment" failures of #40.
- The add-on image now builds `FROM ghcr.io/timlaing/music-assistant-skill:v1.3.5` (the cosign-signed release image published by the skill repository) instead of compiling the skill from the `skill-api` git submodule. The image already ships the patched Python environment, ASK CLI and assets; the add-on layer contributes gunicorn, the ingress service entrypoint and the healthcheck. Identical application code — faster, reproducible builds and a one-line bump for future skill releases.

## 1.3.4

- Update the bundled skill to 1.3.4: package verification no longer fails on `smallIconUri`/`largeIconUri`, which Amazon rewrites during import and export — this was the remaining cause of "Amazon's exported package differs from the approved deployment" reported for es-ES and en-GB; every other field stays fully verified. No add-on changes.

## 1.3.3

- Update the bundled skill to 1.3.3: a failed package verification now names the differing files and JSON paths, the fr-CA and nl-NL interaction models are converted to the current schema with invocation names and a PlayAudio intent, nl-NL gains a manifest entry, and every bundled locale round-trips a full deployment in the test suite; no add-on changes.

## 1.3.2

- Replace the add-on store README with an overview, installation steps, a quick start and support links.
- Update the bundled skill to 1.3.2, which fixes the standalone image build workflow and refreshes documentation wording; no application changes.

## 1.3.1

- Fix personal-skill deployment for the es-ES, es-MX, fr-FR and it-IT locales, which failed final package verification with "Amazon's exported package differs from the approved deployment" (#40).

- Update the bundled skill to 1.3.1, which includes the custom slot type list in every bundled interaction model so Amazon's export matches the approved package.

## 1.3.0

- Promote the personal-skill deployment wizard to stable following maintainer confirmation that it is tested and working.

- Put LWA registration instructions, the developer-console link and generated callback URL in Connect to Amazon.
- Show connection success with a green tick and place setup feedback in its relevant section.
- Offer Trusted, Trusted sub-domain and File certificate choices; validate and deploy public PEM certificates for development testing.
- Use the maintained add-on artwork for the skill icons.
- Wait for running builds and verify the imported package when Amazon omits legacy build-status fields, preserving failure/mismatch checks and accepted-import resume.

## 1.3.0-beta.3

- Show Amazon connection progress and errors beside Connect, validate settings before sign-in and provide a direct sign-in link when pop-ups are blocked.
- Share responsive page styling between Status and Setup; place Setup navigation above the status title and group checks under section headings.
- Put required API username/password in Credentials and additional connection fields in Advanced settings.
- Default the skill endpoint to the public audio URL origin plus `/ma-alexa-skill/`, with an optional override.

## 1.3.0-beta.2

- Fix Home Assistant Open Web UI opening the status page with a doubled slash; accept cached status entry links only through the trusted ingress gateway.

## 1.3.0-beta.1 (candidate)

- Move application settings into the ingress setup page, migrate available legacy values and persist web edits.
- Generate the callback URL and initial API password; mask secrets and provide deliberate provider-password reveal.
- Remove the unused AWS region configuration.

- Provide status/setup through Home Assistant ingress without a separate app login, preserving API authentication.
- Keep the Amazon callback under `/ma-alexa-skill/`, completing sign-in in the original ingress browser.
- Verify configured URL reachability on status with background HTTPS/health/audio checks.

- Replace interactive web ASK CLI setup with self-hosted Amazon browser sign-in and direct management APIs.
- Add explicit existing-skill selection, configuration review and supported package import/build verification.
- Preserve skill identity, other locales and unrelated resources; prevent automatic deletion and duplicate creation retries.
- Persist private credentials/progress and resume accepted imports after restart.
- Add Login with Amazon and certificate options, callback proxy guidance and automated protocol/security tests.
- Live Amazon deployment and Echo acceptance are still required before promotion.

## 1.2.0

- Promote the tested beta after maintainer confirmation of real-device playback through NPM.
- Verify signed base image indexes before publication and in PR builds.
- Document shared-host `/alexa/` and `/ma/` API proxy routing.

## 1.2.0-beta.1

- Update to latest upstream via the maintained Alexa skill fork.
- Fix single-worker playback deadlocks with one threaded worker and direct store access.
- Correct HTTPS stream/artwork rewriting for NPM hostnames and path prefixes.
- Stop stale flow streams and announcements from being enqueued repeatedly.
- Add optional MA voice-control credentials, persistent device mapping and APL settings.
- Add idle-aware status, unauthenticated health checks and fault diagnostics.
- Pin base images and Python dependencies; validate both architecture images in CI.

## 1.1.0

- Update the Alexa skill submodule and support its refactored application layout.
- Add the upstream skill setup UI, locale selection, and optional stream URL validation bypass.
- Run a single application worker so pushed stream state remains consistent.

## 1.0.3

Fix gunicorn worker issues

## 1.0.2

Bugfix environment variable

## 1.0.1

Refactor docker / repo dependencies

## 1.0.0

- Initial release
