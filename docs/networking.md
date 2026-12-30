---
title: Networking and reverse proxy
---

# Networking and reverse proxy

[← Documentation index](index.md)

Alexa needs public HTTPS access to two things:

- the **skill endpoint** (signed POSTs from Amazon, and the Amazon setup callback), served by this add-on on port **5000**;
- the **audio streams**, served by Music Assistant on port **8097**.

Only your proxy's HTTPS port should be exposed to the internet. Keep add-on **5000** and Music Assistant **8097** (and its API on **8095**) internal - direct internet forwarding of those ports is unnecessary.

## Recommended layout: Nginx Proxy Manager

Forward external HTTPS port **443** to Nginx Proxy Manager (NPM). Use two addresses:

| Address                       | NPM upstream              | Setup setting    |
| ----------------------------- | ------------------------- | ---------------- |
| `https://alexa.example.com`   | `http://<HA-LAN-IP>:5000` | `skill_hostname` |
| `https://streams.example.com` | `http://<MA-LAN-IP>:8097` | `ma_hostname`    |

Use a publicly trusted TLS certificate on NPM, and accept signed Alexa POST requests on the skill endpoint without an extra NPM login or access list.

## Shared hostname

If one public hostname serves everything, configure these NPM custom locations. Stream routes preserve their full paths; the skill route strips its prefix.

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

A dedicated stream hostname forwarding all paths to **8097** needs no extra stream locations. A dedicated add-on hostname forwarding all paths to **5000** already covers `/alexa/` and `/ma/`; keep the core `/ma-alexa-skill/` route for the Amazon setup callback. `/status` and `/setup` are served through Home Assistant ingress and need no public locations.

**Streaming-safe NPM settings.** Music Assistant's `/flow/`, `/pluginsource/`, `/source/`, `/announcement/` and `/single/` routes are unbounded live streams with no `Content-Length`. In each NPM custom location for those routes (or the dedicated stream host's Advanced settings), disable proxy buffering and raise the timeouts:

```nginx
proxy_buffering off;
proxy_request_buffering off;
proxy_max_temp_file_size 0;
proxy_read_timeout 3600s;
proxy_send_timeout 3600s;
```

Use `proxy_pass http://<MA-LAN-IP>:8097` **without** a trailing slash or URI path, so the full stream path is preserved (a trailing slash strips the location prefix). NPM regenerates its generated `.conf` files when a proxy host is edited in the UI, so put these directives in the proxy host's **Advanced** field; see [nginx-example.conf](nginx-example.conf) for the equivalent standalone NGINX configuration. With buffering left on, nginx writes the live stream to a temporary file and an early client disconnect (including the add-on's short `Current audio` status probe) makes nginx reset the upstream connection, producing `ClientConnectionResetError, sent <fixed byte count>` lines in Music Assistant's log even while playback continues.

## Music Assistant's API URL

Set Music Assistant's Alexa provider **API URL** to the add-on LAN base URL, for example `http://<HA-LAN-IP>:5000`, without `/ma`, and provide the add-on API credentials in its Basic Auth fields. If Music Assistant connects through the public proxy instead, use the hostname's base URL (for example `https://music.example.com`, without `/ma` or `/ma-alexa-skill/`) and avoid an additional authentication layer on those API locations.

The optional Music Assistant control API on port **8095** is separate from these routes.

## Ports and path prefixes

- The add-on listens on internal port **5000**. Changing the Supervisor host port mapping does not change it; adjust NPM's forwarding port and the LAN API URL to match the mapping.
- The add-on supports a public audio URL path prefix without duplicating it when rewriting stream URLs.
- If a live stream returns 404, compare the same path through the public HTTPS hostname and directly against the internal Music Assistant stream server while the source is streaming. Internal success with a public 404 points at proxy routing; a 404 from both requires investigating the Music Assistant stream URL.

## Home Assistant Cloud (Nabu Casa) is not a public endpoint

Nabu Casa's remote URL terminates at Home Assistant itself: add-ons are reachable only through their ingress pages under `/api/hassio_ingress/<token>/`, with no path routing in front of them. It can never serve `/ma-alexa-skill/` - neither the Amazon setup callback nor the deployed skill endpoint - nor Music Assistant's stream paths. Registering `https://<instance>.ui.nabu.casa/ma-alexa-skill/setup/oauth/callback` with Login with Amazon looks correct and Amazon's consent screen completes, but Home Assistant answers the redirect instead of the add-on, so setup stays disconnected with `connected = false` and null `vendor_id`/`skill_id` ([#92](https://github.com/timlaing/music-assistant-alexa-api/issues/92)).

Current add-on releases refuse a Nabu Casa callback host outright, and block a public callback URL that answers as anything other than this add-on (an HTTP 404, a login redirect) with the status they observed. A probe that cannot connect at all does not block - from inside the container that says nothing about the path the browser and Amazon take.

Give the add-on a public HTTPS hostname whose routing you control, save it as the **Public skill endpoint**, and register the exact callback URL Setup shows in the LWA profile. Nabu Casa still serves Setup and Status remotely through ingress; that private path is unrelated to the public callback.

## Cloudflare Tunnel

A Cloudflare Tunnel in front of NPM works and removes port forwarding and NAT-loopback from the path, but Cloudflare's edge caching and WAF need exclusions for stream paths. A worked configuration and settings checklist is in the [Cloudflare Tunnel example](cloudflare-tunnel/). Other proxies behave the same way; the [NGINX Home Assistant SSL proxy example](nginx-ha-ssl-proxy/) is the maintainer's tested alternative.

## Trusting a reverse proxy

The add-on itself trusts one `X-Forwarded-*` layer (Flask `ProxyFix`), so the documented skill and stream routes need no extra Home Assistant settings. If your proxy also forwards requests to **Home Assistant itself** - for example the web interface behind the NGINX SSL proxy - Home Assistant needs `use_x_forwarded_for: true` and its `trusted_proxies` list, or those proxied requests are rejected. The [NGINX example](nginx-ha-ssl-proxy/) shows the ranges one setup needed.
