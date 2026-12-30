# Music Assistant Alexa API add-on

This maintained add-on packages the [Alexa skill service](https://github.com/timlaing/music-assistant-alexa-skill) for Home Assistant Supervisor on **aarch64** and **amd64**. Add `https://github.com/timlaing/music-assistant-alexa-api` to the Add-on Store repositories and install **Music Assistant Alexa API add-on**. The development wrapper bundled in the skill repository is a separate deployment.

Playback requires public HTTPS access to the skill endpoint and the audio streams; see [Public HTTPS and Nginx Proxy Manager](#public-https-and-nginx-proxy-manager). Full documentation, including troubleshooting, is at https://timlaing.github.io/music-assistant-alexa-api/.

## How to use

1. Open **Web UI → Setup**, configure the public audio URL and save. The **Public skill endpoint** field sits alongside it and defaults to the audio URL's origin plus `/ma-alexa-skill/`; override it only when the skill is served from a different public host than your streams, and save it before copying the callback URL on the next step.
2. Save the API credentials and `locale` (default `en-US`); use **Show saved password** to copy the generated password into Music Assistant. The locale must match the locale registered to your Echo devices — for example `en-GB` for UK-registered devices — or Alexa rejects requests sent with an unexpected locale.
3. Follow [Skill Setup](https://timlaing.github.io/music-assistant-alexa-api/setup.html): register the LWA security profile using Setup's callback URL, connect Amazon, select or create your personal skill, review and deploy. Manual skill/model configuration in the Alexa Developer Console is unnecessary.
4. In Music Assistant's Alexa provider, set **API URL** to the add-on LAN base URL, such as `http://<HA-LAN-IP>:5000`, without `/ma`, and provide the add-on Basic Auth credentials.

Edit application settings on **Web UI → Setup**. API credentials are on the **Application settings** step, the optional Music Assistant control settings have their own **Music Assistant control API** section there, and troubleshooting controls are grouped under **Advanced connection settings**. Legacy Supervisor fields are migration-only after upgrade.

## Configuration

Settings persist privately in `/data/app-settings.json`. On first start, available legacy add-on options and environment values are imported once; subsequent web edits take precedence after restarts. Secrets are masked and blank secret inputs retain existing values. Explicit removal is available for the optional MA token and Amazon secret. Changing API credentials requires updating Music Assistant; changing Amazon credentials requires reconnecting. Saving never deploys to Amazon.

| Option                | Description                                                                                                                                                                                            |
| --------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| `ma_hostname`         | Public HTTPS base URL for Music Assistant streams and local artwork. Required when MA supplies internal stream URLs.                                                                                   |
| `skill_hostname`      | Optional public HTTPS skill endpoint override; blank defaults to the public audio URL origin plus `/ma-alexa-skill/`.                                                                                  |
| `api_username`        | API username. Defaults to `ma-local-alexa-api`.                                                                                                                                                        |
| `api_password`        | API password. A random value is generated and saved when left empty.                                                                                                                                   |
| `locale`              | Alexa locale used by guided setup. Defaults to `en-US`; must match the locale registered to your Echo devices (for example `en-GB` for UK-registered devices).                                         |
| `skip_url_validation` | Defaults to false. Skip only the server-side stream reachability check when local routing prevents it; Alexa still needs public HTTPS access.                                                          |
| `ma_api_url`          | optional local MA control API URL, normally `http://<MA-LAN-IP>:8095`. Unnecessary for basic playback.                                                                                                 |
| `ma_api_token`        | MA access token needed when the control API requires authentication. Distinct from the add-on API credentials.                                                                                         |
| `enable_apl`          | opt into Echo Show artwork and controls. Defaults to false. Skill v2026.12.6+ streams audio via `AudioPlayer.Play` alongside the APL screen, avoiding the earlier ExoPlayer stream-reset issue (#118). |

### Restricting the endpoint to your skill

Your Alexa skill ID is selected in **Web UI → Setup** when you connect Amazon and create or choose your personal skill — it is not configured through a Supervisor option or a `SKILL_ID` environment variable. Setup saves the deployed skill ID in `/data/skill-deployment.json` and `/data/skill-access.json`; on every Alexa POST to `/`, the skill app compares the request's `context.System.application.applicationId` (or `session.application.applicationId`) against that saved ID and rejects requests from other skills before invoking any handler. Completing the guided skill setup is what restricts the endpoint to your skill; until then, inbound skill requests return `503`.

## Public HTTPS and Nginx Proxy Manager

| Address                       | Proxy upstream            | Add-on option    |
| ----------------------------- | ------------------------- | ---------------- |
| `https://alexa.example.com`   | `http://<HA-LAN-IP>:5000` | `skill_hostname` |
| `https://streams.example.com` | `http://<MA-LAN-IP>:8097` | `ma_hostname`    |

Expose NPM's HTTPS port **443** to the internet; keep add-on **5000** and MA stream **8097** internal. Alexa needs public HTTPS audio on both screenless and APL devices. Direct internet forwarding of application ports is unnecessary. Use publicly trusted TLS certificates and allow signed Alexa POST requests without an additional NPM login or access list on the skill proxy.

For a shared public hostname, configure these NPM custom locations. Stream routes preserve their full paths; the skill route strips its prefix.

| NPM location       | Forward to                | Path handling                                         | When needed                                                                 |
| ------------------ | ------------------------- | ----------------------------------------------------- | --------------------------------------------------------------------------- |
| `/ma-alexa-skill/` | `http://<HA-LAN-IP>:5000` | Strip `/ma-alexa-skill/`; forward to the add-on root. | Skill requests and Amazon setup callback.                                   |
| `/flow/`           | `http://<MA-LAN-IP>:8097` | Preserve the full path.                               | Music Assistant queue streams.                                              |
| `/pluginsource/`   | `http://<MA-LAN-IP>:8097` | Preserve the full path.                               | Plugin audio streams using this route.                                      |
| `/source/`         | `http://<MA-LAN-IP>:8097` | Preserve the full path.                               | Live sources, including iPhone audio via AirPlay Receiver.                  |
| `/announcement/`   | `http://<MA-LAN-IP>:8097` | Preserve the full path.                               | Announcement audio using this route.                                        |
| `/imageproxy/`     | `http://<MA-LAN-IP>:8097` | Preserve the full path.                               | Music Assistant artwork.                                                    |
| `/single/`         | `http://<MA-LAN-IP>:8097` | Preserve the full path.                               | Music Assistant single-player stream URLs.                                  |
| `/alexa/`          | `http://<HA-LAN-IP>:5000` | Preserve the full path, including `/alexa/intents`.   | Only if Music Assistant's Alexa provider API URL uses this public hostname. |
| `/ma/`             | `http://<HA-LAN-IP>:5000` | Preserve the full path, including `/ma/push-url`.     | Only if Music Assistant's Alexa provider API URL uses this public hostname. |

A dedicated stream hostname forwarding all paths to **8097** already covers the stream locations and needs no extra custom locations. A dedicated add-on hostname forwarding all paths to **5000** already covers `/alexa/` and `/ma/`; keep the core `/ma-alexa-skill/` route for the Amazon setup callback. `/status` and `/setup` are provided through Home Assistant ingress and need no public NPM locations.

For the stream routes (`/flow/`, `/pluginsource/`, `/source/`, `/announcement/`, `/single/`), add these directives in the NPM proxy host's **Advanced** field (NPM regenerates its location files on UI edits):

```nginx
proxy_buffering off;
proxy_request_buffering off;
proxy_max_temp_file_size 0;
proxy_read_timeout 3600s;
proxy_send_timeout 3600s;
```

Keep `proxy_pass http://<MA-LAN-IP>:8097` without a trailing slash so the full path is preserved. Default `proxy_buffering on` buffers MA's unbounded live streams to disk; an early client disconnect (including the status page's short `Current audio` probe) then resets the upstream connection and logs misleading `ClientConnectionResetError, sent <fixed byte count>` lines in Music Assistant.

If Music Assistant connects directly to the add-on LAN API URL, `/alexa/` and `/ma/` proxy locations are unnecessary. If it connects through the public proxy instead, set its Alexa provider **API URL** to the hostname's base URL (for example, `https://music.example.com`, without `/ma` or `/ma-alexa-skill`). Use the add-on API credentials in its Basic Auth fields and avoid an additional NPM authentication layer on these API locations. The optional Music Assistant control API on **8095** is separate from these routes.

The add-on supports a public audio URL path prefix without duplicating it when rewriting stream URLs. Changing the Supervisor host port mapping does not change internal port **5000**; adjust NPM's forwarding port and the LAN API URL to match the host mapping.

If a live stream returns 404, compare the same path through the public HTTPS hostname and directly against the internal Music Assistant stream server while the source is actively streaming. Internal success with a public 404 points to proxy routing; a 404 from both requires investigation of the Music Assistant stream URL.

### Home Assistant Cloud (Nabu Casa) is not a public endpoint

Nabu Casa's remote URL terminates at Home Assistant itself: add-ons are reachable only through their ingress pages under `/api/hassio_ingress/<token>/`, and there is no path routing in front of them. The URL can therefore never serve `/ma-alexa-skill/` — neither the Amazon setup callback nor the deployed skill endpoint — nor Music Assistant's `/flow/`, `/pluginsource/`, `/source/`, `/announcement/` and `/imageproxy/` stream paths. Registering `https://<instance>.ui.nabu.casa/ma-alexa-skill/setup/oauth/callback` with Login with Amazon looks correct and Amazon's consent screen completes, but the redirect is answered by Home Assistant instead of the add-on: the authorization code never arrives, and setup stays disconnected with `connected = false` and null `vendor_id`/`skill_id` ([#92](https://github.com/timlaing/music-assistant-alexa-api/issues/92)).

Current add-on releases make **Connect to Amazon** fail fast instead of ending in that silent dead end: a Nabu Casa callback host is refused outright, and a public callback URL that answers as anything other than this add-on (an HTTP 404, a login redirect) is blocked with the status it observed. A probe that cannot connect at all does not block — from inside the container that says nothing about the path the browser and Amazon take.

To use this add-on, give it a public HTTPS hostname whose routing you control: work the [Public HTTPS and Nginx Proxy Manager](#public-https-and-nginx-proxy-manager) table above (Nginx Proxy Manager on port 443, a Cloudflare Tunnel in front of one, or the NGINX Home Assistant SSL proxy). Save that hostname as the **Public skill endpoint**, then register the exact callback URL Setup shows you — that hostname plus `/ma-alexa-skill/setup/oauth/callback` — in the LWA profile's **Allowed Return URLs**, and connect again. Nabu Casa still serves Setup and Status remotely through ingress — that path is private by design and unrelated to the public callback.

### Optional Nabu Casa cloud webhook (not supported)

A companion Home Assistant integration could in principle expose an unauthenticated Nabu Casa view under `/api/music_assistant_alexa_skill` that forwards skill POSTs to this add-on and audio to Music Assistant, but this add-on does not ship or support it. Concrete blockers:

- **Auth/callback:** that view covers only the skill POST and stream proxy. It does not expose the Login with Amazon callback (`/setup/oauth/callback`) that **Connect to Amazon** needs, so setup cannot complete through Nabu Casa alone.
- **Ingress/auth boundaries:** the skill POST and stream endpoints must stay unauthenticated for Amazon and Echo, while `/ma`, `/alexa`, `/setup`, `/status` and ingress stay protected. A generic proxy would bypass those boundaries; a safe version needs a strict path allowlist.
- **Registration:** the add-on would need an authenticated way to publish its internal base URL to Home Assistant and to consume Nabu Casa URLs, plus a change to the callback-host guard that currently rejects Nabu Casa (#92).
- **Stream path:** audio would traverse Home Assistant Cloud and Home Assistant core in addition to Music Assistant, adding the failure modes already documented for #40.

Keep the documented public HTTPS hostname requirement (Nginx Proxy Manager, a Cloudflare Tunnel in front of one, or the NGINX Home Assistant SSL proxy).

## Voice controls, persistence and status

Use `/devices` to map each opaque Alexa device ID to its actual MA `player_id`, rather than the player display name. With optional MA control credentials, next, previous and start-over route to MA. Pause, stop and resume also synchronize mapped players, while retaining Alexa AudioPlayer handling and one-shot suppression of commands echoed back by MA.

Device mappings persist at `/data/device_players.json`, and ASK credentials at `/data/.ask`, across add-on upgrades. `/health` checks process liveness without authentication; candidate status/setup pages use Home Assistant ingress without a second login; playback APIs retain the configured credentials. An idle state before the first pushed stream is normal.

Independent simultaneous streams remain an upstream limitation. The add-on container checks do not validate the skill repository's standalone Docker image or bundled development wrapper.

## Personal skill deployment

Open `/status` and `/setup` through the add-on Web UI in Home Assistant ingress, with no second app login. The private ingress port is 8099; APIs remain on 5000. Set the registered callback to `https://your-public-host/ma-alexa-skill/setup/oauth/callback`, covered by the existing core skill proxy route. No public `/setup` or `/status` locations are required. The status page checks public URL reachability in the background. See [Skill Setup](https://timlaing.github.io/music-assistant-alexa-api/setup.html).

### Migration from older releases

The add-on keeps a legacy Supervisor schema with migration-only labels so existing configuration survives an upgrade. Settings are imported once into `/data/app-settings.json`; all later edits belong in ingress Setup, and edits to the legacy fields are ignored. The unused AWS region option has been removed.

### Leading whitespace in the API username (HTTP 401)

A username or password copied with a leading or trailing space makes Music Assistant's Basic Auth request fail with HTTP 401 even though the credentials look correct. The add-on now trims `api_username` on save, on legacy import and when reading it from the environment or a secret file, and rejects an empty value. If a 401 persists after upgrading, re-save the API credentials in **Web UI → Setup** (or regenerate them) and update Music Assistant's Alexa provider with the trimmed values.

## Troubleshooting

### Which failure is this?

Several faults share near-identical symptoms ([#40](https://github.com/timlaing/music-assistant-alexa-api/issues/40), [#92](https://github.com/timlaing/music-assistant-alexa-api/issues/92)). Match yours before working the sequence below:

| What you see                                                                                                                                                                                                                                                            | Failure class                                                                                                                                                                                                                 | What to do                                                                                                                                                                                                                                                                                    |
| ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Amazon consent succeeds but the add-on stays disconnected (`connected = false`, null `vendor_id`/`skill_id`), and **Connect to Amazon** reports **"Home Assistant Cloud (Nabu Casa) cannot host the Amazon callback"** or **"The public callback URL answered HTTP …"** | The public hostname does not route `/ma-alexa-skill/` back to the add-on — a Nabu Casa-only URL, a missing proxy location, or a login layer in front ([#92](https://github.com/timlaing/music-assistant-alexa-api/issues/92)) | Put a public HTTPS proxy in front per the table above; Nabu Casa cannot. Save it as the skill endpoint, update the LWA **Allowed Return URL**, and connect again — see [Home Assistant Cloud (Nabu Casa) is not a public endpoint](#home-assistant-cloud-nabu-casa-is-not-a-public-endpoint). |
| Step 4 or the deployment fails with **"Amazon's exported package differs from the approved deployment"**                                                                                                                                                                | Package fingerprint mismatch: a bundled locale model without the custom slot list, differing icon URIs, or Amazon's optional `skill-package/` wrapper                                                                         | Update the add-on; current releases name the differing file and field.                                                                                                                                                                                                                        |
| Playback works, then fails after an idle period; the add-on log shows **`Audio URL returned HTTP 404`**                                                                                                                                                                 | Stale one-shot `/flow/` URL                                                                                                                                                                                                   | Current skill versions validate the stored URL and ask Music Assistant to resume the player for a fresh one. If it persists, work step 3 below.                                                                                                                                               |
| The skill logs HTTP 200, Alexa fails at **`offsetInMilliseconds: 0`**, every status check is green and the log has no 404                                                                                                                                               | The Echo's fetch path: proxy, DNS or a CDN/WAF in front                                                                                                                                                                       | Work the steps below, then [Isolate the broken hop](#isolate-the-broken-hop).                                                                                                                                                                                                                 |
| Music Assistant logs **`Received unhandled GET request to /flow/…`** while the skill answers **`PlayAudio`**                                                                                                                                                            | Stale or mismatched one-shot `/flow/` URL (wrong player/session)                                                                                                                                                              | Replay from the intended player; check Music Assistant for rate limiting (`Too Many Requests`); keep `ma_api_url` and `ma_api_token` set so stale URLs can be recovered. If it persists, collect MA and add-on logs.                                                                          |
| Music Assistant's Alexa provider sign-in returns to Sign in / "There was a problem" after `/ap/cvf/verify`                                                                                                                                                              | Amazon CVF verification through MA's login proxy (upstream of this add-on)                                                                                                                                                    | Retry in a private window or with a preferred 2SV authenticator; or sign in directly on Amazon and paste the `/ap/maplanding` URL into the proxy. Not an add-on routing fault.                                                                                                                |
| Status shows `streamUrl` as `http://…` or a LAN IP, or a stream URL plays in a browser but the Echo fails                                                                                                                                                               | Public stream URL / Tailscale Funnel routing                                                                                                                                                                                  | Use an HTTPS hostname on port 443 with no port suffix for the public audio URL; set Music Assistant's Published IP to the same hostname; avoid split-horizon DNS resolving it to a private IP from the Echo; ensure the Echo can reach the proxy on 443.                                      |

**First play after an idle period fails, the second works.** A pooled keep-alive connection was closed by the server, and aiohttp does not retry the POST. Update the add-on (1.3.12+) and Music Assistant (2.11+); the `players/cmd/play_pause` variant goes to Amazon via alexapy, upstream of this add-on.

**Every status-page check runs from the add-on's own network view.** It proves that the add-on, its proxy and Music Assistant are wired together — it cannot prove the path an Echo takes. Only a test on a real device does, which is why all the checks can pass while playback still fails. Checks that report **Unknown** for the Music Assistant API need `ma_api_url` and `ma_api_token`. Set them on the **Application settings** step of **Web UI → Setup**; they are also accepted as legacy Supervisor options in the add-on **Configuration** tab, which the first start after an upgrade imports once. Without them the Now playing and Alexa players checks stay **Unknown**, the Devices page lists no Music Assistant players, voice pause/resume/stop no longer synchronizes Music Assistant's player (Alexa's own AudioPlayer controls still work — Music Assistant's state is what drifts), and the skill cannot recover an expired one-shot stream URL — basic playback still works.

**The skill answers but the Echo stays silent.** Music Assistant shows the track as playing, the add-on logs HTTP 200 for the `PlayAudio` request, and Alexa still fails with `MEDIA_ERROR_SERVICE_UNAVAILABLE` and `offsetInMilliseconds: 0`. Work through these in order:

1. Open the Alexa app → **Alexa Privacy → Review Alexa History** and find the invocation. A request that never appears there never reached the add-on — either the deployed invocation name no longer matches what Music Assistant says (step 2), or it was lost in DNS, TLS or proxy routing rather than at playback.
2. Music Assistant starts playback with a scripted voice command that must address the skill's invocation name - `music assistant` in **every** locale for current releases. A skill deployed with an older `<language> radio` name never matches that command, so nothing appears in Alexa History. Re-deploy from **Skill setup**: select **Review settings**, then **Deploy approved settings**, to adopt the bundled model, then relearn the launch phrase. The status page's **Invocation name** check compares the deployed name against Music Assistant's start command for the configured locale and fails on any mismatch.
3. Music Assistant's `/flow/` queue URLs are one-shot: once a flow session has streamed to the end, Music Assistant answers 404 for that stored URL. Recent skill versions validate a stored URL before handing it to Alexa and ask Music Assistant to resume the player for a fresh one. An add-on log line `Audio URL returned HTTP 404` means the stored URL was dead and no replacement was pushed. A Music Assistant log `Received unhandled GET request to /flow/…` means the stored URL is stale or belongs to another player/session.
4. `Stream host: HTTPS reachable (HTTP 404)` is the expected result for the bare stream origin — Music Assistant has no route at `/`, and the yellow row is healthy. A red 502 instead means the proxy accepted the connection but could not reach Music Assistant upstream.
5. A local resolver — AdGuard Home, Pi-hole, router DNS — that rewrites the public hostname to a LAN address makes every add-on reachability check resolve internally and test only the LAN loopback. The checks can be fully green while the Echo's path (public DNS → home IP → router hairpin/NAT-loopback) is broken, and the skill endpoint still works because Alexa's POSTs arrive from Amazon over the public path, bypassing the rewrite (issue #40). **How to check:** AdGuard Home's Query log during a failed playback — does the Echo's client query the hostname, and what answer does it get? **Fixes:** make the Echo use the rewriting resolver, enable hairpin/NAT-loopback on the router, or add a local DNS/host entry for the device.
6. `/flow/`, `/pluginsource/`, `/source/`, `/announcement/` and `/imageproxy/` must each preserve their full path to port **8097**; a location that strips a prefix breaks audio while the skill endpoint stays healthy.
7. If requests cross a reverse proxy, Home Assistant must trust its `X-Forwarded-For` or proxied requests are rejected. See the [NGINX Home Assistant SSL proxy example](https://github.com/timlaing/music-assistant-alexa-api/tree/main/docs/nginx-ha-ssl-proxy) for the ranges one setup needed.
8. Collect the add-on log around the failed request, the proxy's error log for the same seconds, and the Alexa History entry. The skill's diagnostics download adds its own configuration and the read-only Music Assistant channel checks. Logs can be shared privately on Discord (timlaing).

### Isolate the broken hop

When the sequence above has ruled everything out, three tests separate the remaining causes. All three come from closing [#40](https://github.com/timlaing/music-assistant-alexa-api/issues/40), where a correct proxy configuration and green checks hid a fault on the device path:

1. **Does the Echo's request reach you at all?** Start a playback that fails and watch the proxy access log at that moment (the NGINX add-on writes it to its add-on log; add `access_log /dev/stdout;` to the stream location if you don't see stream requests). No `GET /flow/…` line means the Echo never reached your proxy — the fault is DNS, hairpin/NAT-loopback or a CDN challenge in front (step 5 and the Cloudflare section below). A `200` line means it arrived and was served, so the problem is in the response itself. An error status points at the proxy → Music Assistant hop (step 6).
2. **Fetch the failing URL from outside your LAN.** Copy the `/flow/…` URL from the log and, on mobile data rather than Wi-Fi, run `curl -N -o /dev/null -w '%{http_code} %{size_download}\n' '<flow-url>'`. Bytes should download and `size_download` should keep climbing. A headers-only `200` with a stalled transfer means something between the origin and the internet is buffering or challenging the stream.
3. **Test hairpin/NAT-loopback explicitly.** From a LAN device, resolve the public hostname to your home public IP instead: `curl --resolve <host>:443:<home-public-ip> https://<host>/<path>`. Many routers do not loop LAN→WAN→LAN traffic back — exactly the gap that a local DNS rewrite (step 5) hides from every other check.

4. **Music Assistant rejects the flow URL.** If Music Assistant logs `Received unhandled GET request to /flow/…`, the Echo reached Music Assistant but the URL is stale or belongs to another player/session. Replay from the intended player and check Music Assistant for rate limiting (`Too Many Requests`); the add-on cannot rewrite the URL.

5. **Tailscale / public hostname from the Echo's view.** Resolve the stream hostname from the Echo's network: it must answer with the public IP and serve HTTPS on port 443. If a browser or the add-on's own check succeeds while the Echo fails, suspect split-horizon DNS rewriting the hostname to a private address, or a stream URL on a non-443 port.

**Fastest confirmation:** if test 1 shows no line from the Echo, point the Echo at the resolver that rewrites the hostname to your LAN address (or add a local DNS/host entry for it) and retry. Playback starting immediately proves the diagnosis with no further digging.

### Cloudflare or another CDN/WAF in front

**Cloudflare (or another CDN/WAF) between Amazon and the skill or stream host** breaks audio while the skill itself stays healthy; two reports are in [#40](https://github.com/timlaing/music-assistant-alexa-api/issues/40).

1. **Edge caching of `.mp3`.** Music Assistant's `/flow/<…>/<player>.mp3` URLs match Cloudflare's default cacheable extension list, so the edge can cache a live one-shot stream and replay a stale copy. Fetch a flow URL and read the `cf-cache-status` response header: it must be `DYNAMIC` or `MISS`, never `HIT`.
2. **Bot Fight Mode, security level and WAF rules.** These can answer Amazon's server-side fetches with an HTML/JS challenge (HTTP 403 or 503) instead of audio. The Echo cannot execute the challenge, and the failure looks identical to `MEDIA_ERROR_SERVICE_UNAVAILABLE` at offset 0.
3. **Certificate type.** With a Cloudflare edge certificate, the skill must use the **wildcard / sub-domain** certificate option in the Alexa Developer Console; the "trusted CA" option left the simulator unable to reach the skill in [#40](https://github.com/timlaing/music-assistant-alexa-api/issues/40). The add-on's **Skill setup** maps this to **Trusted sub-domain**.
4. **Bypass recipe.** Grey-cloud (set to DNS-only) the stream host so audio traffic bypasses the edge, or exclude `/flow/` from the cache and challenge rules. In the #40 worked examples, the wildcard certificate option with Cloudflare Tunnel → Nginx Proxy Manager worked, and dropping Cloudflare Tunnels for DuckDNS restored playback on another setup.

#### Cloudflare Tunnel specifics

A tunnel changes both the failure modes and the fixes:

- **Tunneled hostnames are always proxied.** Cloudflare Tunnel requires the DNS record to be orange-clouded, so the grey-cloud bypass above is not available for that hostname. Use exclusions instead: a Cache Rule that bypasses cache for `/flow/`, `/pluginsource/`, `/source/`, `/announcement/` and `/imageproxy/`, and a WAF skip rule (or Bot Fight Mode off) for the skill and stream hostnames.
- **A tunnel removes port forwarding and NAT-loopback from the path.** Alexa's POSTs and the Echo's audio fetch reach the Cloudflare edge, and `cloudflared` dials out to your network — so a setup whose router cannot hairpin LAN→WAN→LAN traffic (step 5) works over a tunnel even though direct port forwarding does not. Moving the stream host onto a tunnel is one of the fixes for that failure.
- **Route the paths with a proxy, not with `cloudflared` alone.** `cloudflared` ingress rules match a path but never rewrite it, so the `/ma-alexa-skill/` prefix cannot be stripped on the way to the add-on's root routes — pointing a tunnel straight at the add-on serves that prefix to a 404. Keep the tunnel in front of Nginx Proxy Manager (or the NGINX Home Assistant SSL proxy) and reuse the location table above; the end-to-end worked example in [#40](https://github.com/timlaing/music-assistant-alexa-api/issues/40) used exactly that shape. See the repository's [`docs/cloudflare-tunnel`](https://github.com/timlaing/music-assistant-alexa-api/tree/main/docs/cloudflare-tunnel) example for a worked configuration and settings checklist.
- **Certificate type:** with Cloudflare's edge certificate, select **Trusted sub-domain** in **Skill setup** (item 3 above).
- **Diagnose on both sides:** the `cloudflared` access log shows whether the edge delivered the request and what the origin answered, while the proxy log shows whether the Echo's `GET /flow/…` arrived ([test 1 above](#isolate-the-broken-hop)). Together they locate the break in one pass.
