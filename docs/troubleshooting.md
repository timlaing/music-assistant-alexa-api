---
title: Troubleshooting
---

# Troubleshooting

[← Documentation index](index.md)

## Start here: every check is the add-on's view

Status-page checks run from the add-on's own network position. They prove the add-on, its proxy and Music Assistant are wired together - they cannot prove the path an Echo takes. Only a test on a real device does, which is why all checks can pass while playback still fails.

- `Stream host: HTTPS reachable (HTTP 404)` on the bare origin is expected - Music Assistant has no route at `/`. It proves only that the HTTPS endpoint answers, not that the proxy reaches Music Assistant, so also test a real stream route.
- A red **502** instead means the proxy accepted the connection but could not reach Music Assistant.
- **Unknown** Music Assistant API checks mean the control API URL and token are not set - see [Voice controls](voice-controls.md).

## Which failure is this?

| What you see                                                                                                                                                                                                | Failure class                                                                                                                                        | What to do                                                                                                                                                                                                                                                                                                            |
| ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Amazon consent succeeds but the add-on stays disconnected (`connected = false`, null `vendor_id`/`skill_id`), and **Connect to Amazon** reports a Nabu Casa or public-URL problem                           | The public hostname does not route `/ma-alexa-skill/` back to the add-on - a Nabu Casa-only URL, a missing proxy location, or a login layer in front | Put a public HTTPS proxy in front per [Networking](networking.md); Nabu Casa cannot do it. Save it as the skill endpoint, update the LWA **Allowed Return URL**, and connect again.                                                                                                                                   |
| The skill logs HTTP 200, but Alexa fails at `offsetInMilliseconds: 0` (often `MEDIA_ERROR_SERVICE_UNAVAILABLE`), every status check is green and the log has no 404                                         | The Echo's fetch path: proxy, DNS or a CDN/WAF in front                                                                                              | Work the sequence below, then [Isolate the broken hop](#isolate-the-broken-hop).                                                                                                                                                                                                                                      |
| Playback works, then fails after an idle period; the add-on log shows `Audio URL returned HTTP 404`                                                                                                         | Stale one-shot `/flow/` URL                                                                                                                          | Recent skill versions ask Music Assistant to resume the player for a fresh URL. If the 404 persists, check the stream route ([Networking](networking.md)) and step 3 below, and make sure the Music Assistant API URL and access token are set ([Voice controls](voice-controls.md)) - stale-URL recovery needs them. |
| The first play after an idle period fails ("The command to the player failed"), the second works                                                                                                            | A pooled keep-alive connection closed by the server; aiohttp does not retry the POST                                                                 | Update to add-on **1.3.12+** (responses close connections) and Music Assistant **2.11+** (retries the push once). The `players/cmd/play_pause` variant goes to Amazon via alexapy, upstream of this add-on.                                                                                                           |
| Music Assistant logs `Received unhandled GET request to /flow/…` while the skill answers `PlayAudio`                                                                                                        | Stale or mismatched one-shot `/flow/` URL (wrong player/session)                                                                                     | Replay from the intended player; check Music Assistant for rate limiting (`Too Many Requests`); make sure the MA control API URL and token are set so stale URLs can be recovered. If it persists, collect MA and add-on logs.                                                                                        |
| Music Assistant's Alexa provider sign-in returns to Sign in / "There was a problem" after `/ap/cvf/verify`                                                                                                  | Amazon CVF verification through MA's login proxy (upstream of this add-on)                                                                           | Retry in a private window or with a preferred 2SV authenticator; or sign in directly on Amazon and paste the `/ap/maplanding` URL into the proxy. Not an add-on routing fault.                                                                                                                                        |
| Status shows `streamUrl` as `http://…` or a LAN IP, or a stream URL plays in a browser but the Echo fails                                                                                                   | Public stream URL / Tailscale Funnel routing                                                                                                         | Use an HTTPS hostname on port 443 with no port suffix for the public audio URL; set Music Assistant's Published IP to the same hostname; avoid split-horizon DNS resolving it to a private IP from the Echo; ensure the Echo can reach the proxy on 443.                                                              |
| Music Assistant logs `ClientConnectionResetError, sent <same fixed byte count>` repeatedly while playback continues, and the proxy error log reports `an upstream response is buffered to a temporary file` | Proxy buffering on an unbounded `/flow/` stream, reset by an early client disconnect (including the add-on's `Current audio` probe)                  | Disable `proxy_buffering`, `proxy_request_buffering`, `proxy_max_temp_file_size`, and raise `proxy_read_timeout`/`proxy_send_timeout` for the MA stream locations — see [Streaming-safe NPM settings](networking.md#streaming-safe-npm-settings).                                                                     |

## The skill answers but the Echo stays silent

Music Assistant shows the track as playing, the add-on logs HTTP 200 for the `PlayAudio` request, and Alexa still fails with `MEDIA_ERROR_SERVICE_UNAVAILABLE` at offset 0. Work through these in order:

1. **Read what Alexa actually did.** In the Alexa app, open **Alexa Privacy → Review Alexa History** and find the invocation. A request that never appears there never reached the add-on - either the invocation name does not match what Music Assistant says (step 2), or it was lost in DNS, TLS or proxy routing.
2. **Check the invocation name.** Music Assistant starts playback with a scripted voice command addressing the skill's invocation name - `music assistant` in every locale for current releases. A skill deployed with an older name (for example `<language> radio`) never matches. In **Skill setup**, select **Review settings** then **Deploy approved settings** to adopt the bundled model, and relearn the launch phrase. The status page's **Invocation name** check compares the deployed name with Music Assistant's start command for the configured locale.
3. **Confirm the stream URL is still live.** Music Assistant's `/flow/` queue URLs are one-shot: once a flow session has streamed to the end, the stored URL returns 404. Current skill versions validate a stored URL before handing it to Alexa and ask Music Assistant to resume the player for a fresh one. An add-on log line `Audio URL returned HTTP 404` means the stored URL was dead and no replacement was pushed. A Music Assistant log `Received unhandled GET request to /flow/…` means the stored URL is stale or belongs to another player/session.
4. **Check reachability colours honestly.** Test a real audio URL as well as the bare origin - see the note at the top.
5. **Beware split-horizon DNS.** If a local resolver - AdGuard Home, Pi-hole, router DNS - rewrites the public hostname to a LAN address, every add-on check resolves internally and tests only the LAN loopback. The checks can be fully green while the Echo's path (public DNS → home IP → router hairpin/NAT-loopback) is broken, and the skill endpoint still works because Alexa's POSTs arrive from Amazon over the public path, bypassing the rewrite ([#40](https://github.com/timlaing/music-assistant-alexa-api/issues/40)). **Check:** the AdGuard query log during a failed playback. **Fix:** point the Echo at the rewriting resolver, enable hairpin/NAT-loopback on the router, or add a local DNS/host entry for the device.
6. **Verify the proxy forwards full stream paths without buffering.** `/flow/`, `/pluginsource/`, `/source/`, `/announcement/`, `/imageproxy/` and `/single/` must preserve their full paths to port **8097**. A location that strips a prefix (for example `proxy_pass http://<MA-LAN-IP>:8097/;` with a trailing slash), or one that exists only for the skill route, silently breaks audio while the skill endpoint stays healthy. For the audio stream locations, also disable `proxy_buffering` and `proxy_request_buffering`, set `proxy_max_temp_file_size 0`, and raise `proxy_read_timeout`/`proxy_send_timeout` to `3600s` — see [networking.md](networking.md#streaming-safe-npm-settings).
7. **Trust the proxy's client address where relevant.** The add-on trusts one forwarded layer itself. If your proxy also forwards to Home Assistant (for example its web interface), set `use_x_forwarded_for` and `trusted_proxies` there - see the [NGINX example](nginx-ha-ssl-proxy/).
8. **Collect logs for a report.** The add-on log around the failed request, the proxy error log for the same seconds and the Alexa History entry are usually enough. The skill's diagnostics download adds its configuration and the read-only Music Assistant channel checks. Logs can be shared privately on Discord (timlaing).

## Isolate the broken hop

When the sequence above has ruled everything out, three tests separate the remaining causes (all from closing [#40](https://github.com/timlaing/music-assistant-alexa-api/issues/40), where a correct proxy and green checks hid a fault on the device path):

1. **Does the Echo's request reach you at all?** Start a failing playback and watch the proxy access log at that moment (the NGINX add-on writes it to its log; add `access_log /dev/stdout;` to the stream location if needed). NGINX writes the entry after the last response bytes are sent, so judge a missing line only once the request has ended. No `GET /flow/…` line means the Echo never reached your proxy - the fault is DNS, hairpin/NAT-loopback or a CDN challenge in front. A `200` line means it arrived and was served, so the problem is in the response. An error status points at the proxy → Music Assistant hop.
2. **Fetch the failing URL from outside your LAN.** Copy the `/flow/…` URL from the log and, on mobile data rather than Wi-Fi:

   ```bash
   curl -N -o /dev/null --max-time 20 -w '\n%{http_code} %{size_download}\n' '<flow-url>'
   ```

   Watch the progress meter while it runs, then read the final count: bytes should keep arriving. (`-w` prints only when the transfer ends, so it cannot show progress live.) A headers-only `200` with a stalled transfer means something between the origin and the internet is buffering or challenging the stream.

3. **Test hairpin/NAT-loopback explicitly.** From a LAN device, resolve the public hostname to your home public IP instead:

   ```bash
   curl --resolve <host>:443:<home-public-ip> https://<host>/<path>
   ```

   Many routers do not loop LAN→WAN→LAN traffic back - exactly the gap a local DNS rewrite hides from every other check.

4. **Music Assistant rejects the flow URL.** If Music Assistant logs `Received unhandled GET request to /flow/…`, the Echo reached Music Assistant but the URL is stale or belongs to another player/session. Replay from the intended player and check Music Assistant for rate limiting (`Too Many Requests`); the add-on cannot rewrite the URL.

5. **Tailscale / public hostname from the Echo's view.** Resolve the stream hostname from the Echo's network: it must answer with the public IP and serve HTTPS on port 443. If a browser or the add-on's own check succeeds while the Echo fails, suspect split-horizon DNS rewriting the hostname to a private address, or a stream URL on a non-443 port.

**Fastest confirmation:** if test 1 shows no line from the Echo, point the Echo at the resolver that rewrites the hostname to your LAN address (or add a local DNS/host entry) and retry. Playback starting immediately proves the diagnosis.

## Cloudflare or another CDN/WAF in front

A CDN/WAF between Amazon and your skill or stream host can break audio while the skill stays healthy ([#40](https://github.com/timlaing/music-assistant-alexa-api/issues/40)):

1. **Edge caching of `.mp3`.** Music Assistant's `/flow/<…>/<player>.mp3` URLs match Cloudflare's default cacheable extension list, so the edge can cache a live one-shot stream and replay a stale copy. Check the `cf-cache-status` header on a flow URL: it must be `DYNAMIC` or `MISS`, never `HIT`.
2. **Bot Fight Mode, security level and WAF rules.** These can answer Amazon's server-side fetches with an HTML/JS challenge (403/503) instead of audio. The Echo cannot execute the challenge, and the failure looks identical to `MEDIA_ERROR_SERVICE_UNAVAILABLE` at offset 0.
3. **Certificate type.** With a Cloudflare edge certificate, select **Trusted sub-domain** in **Skill setup**; the plain **Trusted** option left the simulator unable to reach the skill in #40. Redeploy after changing it.

**Bypass recipe.** Grey-cloud (DNS-only) the stream host so audio bypasses the edge, or exclude `/flow/` from cache and challenge rules.

### Cloudflare Tunnel specifics

- **Tunneled hostnames are always proxied.** The DNS record must stay orange-clouded, so the grey-cloud bypass is unavailable. Use exclusions instead: a Cache Rule bypassing `/flow/`, `/pluginsource/`, `/source/`, `/announcement/` and `/imageproxy/`, a WAF skip rule for your custom rules, and Bot Fight Mode off if it is challenging the Echo. Note that Bot Fight Mode is zone-wide: disabling it removes that protection from every site in the Cloudflare zone, so consider a separate zone for these hostnames instead.
- **A tunnel removes port forwarding and NAT-loopback from the path.** Alexa's POSTs and the Echo's audio fetch reach the edge, and `cloudflared` dials out to your network - so a setup whose router cannot hairpin works over a tunnel where direct port forwarding does not.
- **Route paths with a proxy, not `cloudflared` alone.** `cloudflared` ingress rules match paths but never rewrite them, so the `/ma-alexa-skill/` prefix cannot be stripped on the way to the add-on. Keep the tunnel in front of NPM (or the NGINX SSL proxy) and reuse the [location table](networking.md#shared-hostname).
- **Diagnose on both sides:** the `cloudflared` log shows whether the edge delivered the request and what the origin answered; the proxy log shows whether the Echo's `GET /flow/…` arrived. Request-level lines need debug logging (`cloudflared ... --loglevel debug`), and those lines can contain sensitive headers - enable it only while diagnosing and turn it off afterwards.

See the [Cloudflare Tunnel example](cloudflare-tunnel/) for a worked configuration.

## Leading whitespace in the API username (HTTP 401)

A username or password copied with a leading or trailing space makes Music Assistant's Basic Auth request fail with HTTP 401 even though the credentials look correct. The skill now trims `api_username` on save, on legacy import and when reading it from the environment or a secret file, and rejects an empty value. If a 401 persists after upgrading, re-save the API credentials in **Web UI → Setup** (or regenerate them) and update Music Assistant's Alexa provider with the trimmed values.
