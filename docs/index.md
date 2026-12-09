---
title: Music Assistant Alexa API add-on
---

Turn Amazon Echo devices into Music Assistant players.

This add-on packages the [Music Assistant Alexa skill service](https://github.com/timlaing/music-assistant-alexa-skill) for Home Assistant Supervisor on **aarch64** and **amd64**. It runs the API that Music Assistant's Alexa player provider talks to, and its Setup page registers a personal Alexa skill in your own Amazon developer account.

## Requirements

- Home Assistant OS or Supervised, with Music Assistant installed
- An Echo device
- An Amazon developer account and a Login with Amazon (LWA) security profile
- A public HTTPS hostname for the skill endpoint and audio streams - see [Networking and reverse proxy](networking.md)

## Quick start

1. Add this repository to the Home Assistant add-on store and install **Music Assistant Alexa API add-on**.
2. Start the add-on and open **Web UI → Setup** through Home Assistant ingress.
3. Save the public audio URL and API credentials, connect Amazon and deploy your skill - see [Skill setup](setup.md).
4. In Music Assistant's Alexa player provider, set **API URL** to the add-on LAN address (for example `http://<HA-LAN-IP>:5000`) and use the add-on API credentials for Basic Auth.

## Documentation

- [Installation](installation.md)
- [Skill setup](setup.md)
- [Configuration](configuration.md)
- [Networking and reverse proxy](networking.md)
- [Voice controls and Echo Show](voice-controls.md)
- [Troubleshooting](troubleshooting.md)
- [Cloudflare Tunnel example](cloudflare-tunnel/)
- [NGINX Home Assistant SSL proxy example](nginx-ha-ssl-proxy/)

## Support

- Issues and requests: [timlaing/music-assistant-alexa-api](https://github.com/timlaing/music-assistant-alexa-api/issues)
- Release history: [Releases](https://github.com/timlaing/music-assistant-alexa-api/releases)

Many thanks to [@alams154](https://github.com/alams154) for the original API that this add-on packages.
