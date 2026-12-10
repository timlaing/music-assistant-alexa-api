# Music Assistant Alexa API add-on

[![Test](https://github.com/timlaing/music-assistant-alexa-api/actions/workflows/test.yml/badge.svg)](https://github.com/timlaing/music-assistant-alexa-api/actions/workflows/test.yml)
[![Lint](https://github.com/timlaing/music-assistant-alexa-api/actions/workflows/lint.yaml/badge.svg)](https://github.com/timlaing/music-assistant-alexa-api/actions/workflows/lint.yaml)
[![Quality Gate Status](https://sonarcloud.io/api/project_badges/measure?project=timlaing_music-assistant-alexa-api&metric=alert_status)](https://sonarcloud.io/summary/new_code?id=timlaing_music-assistant-alexa-api)
[![Documentation](https://img.shields.io/badge/docs-GitHub%20Pages-blue)](https://timlaing.github.io/music-assistant-alexa-api/)
[![License](https://img.shields.io/github/license/timlaing/music-assistant-alexa-api)](LICENSE)

Turn Amazon Echo devices into Music Assistant players. This repository packages the [Music Assistant Alexa skill service](https://github.com/timlaing/music-assistant-alexa-skill) as a Home Assistant Supervisor add-on for **aarch64** and **amd64**.

[![Open your Home Assistant instance and show the add add-on repository dialog with a specific repository URL pre-filled.](https://my.home-assistant.io/badges/supervisor_add_addon_repository.svg)](https://my.home-assistant.io/redirect/supervisor_add_addon_repository/?repository_url=https://github.com/timlaing/music-assistant-alexa-api)

## Quick start

1. Add this repository to the Home Assistant add-on store (badge above) and install **Music Assistant Alexa API add-on**.
2. Start the add-on and open **Web UI → Setup** through Home Assistant ingress.
3. Save the public audio URL and API credentials, connect Amazon and deploy your personal Alexa skill - see [Skill setup](https://timlaing.github.io/music-assistant-alexa-api/setup.html).
4. In Music Assistant's Alexa player provider, set **API URL** to `http://<HA-LAN-IP>:5000` (without `/ma`) and use the add-on API credentials for Basic Auth.

Alexa needs public HTTPS endpoints for the skill and the audio streams. Home Assistant Cloud (Nabu Casa) cannot provide them - see [Networking](https://timlaing.github.io/music-assistant-alexa-api/networking.html).

## Documentation

Full documentation: **https://timlaing.github.io/music-assistant-alexa-api/**

- [Installation](https://timlaing.github.io/music-assistant-alexa-api/installation.html)
- [Skill setup](https://timlaing.github.io/music-assistant-alexa-api/setup.html)
- [Configuration](https://timlaing.github.io/music-assistant-alexa-api/configuration.html)
- [Networking and reverse proxy](https://timlaing.github.io/music-assistant-alexa-api/networking.html)
- [Voice controls and Echo Show](https://timlaing.github.io/music-assistant-alexa-api/voice-controls.html)
- [Troubleshooting](https://timlaing.github.io/music-assistant-alexa-api/troubleshooting.html)

The add-on's own **Documentation** tab shows the quick reference in [DOCS.md](music-assistant-alexa-api/DOCS.md).

## Support

- Issues and requests: [timlaing/music-assistant-alexa-api](https://github.com/timlaing/music-assistant-alexa-api/issues)
- Release history: [Releases](https://github.com/timlaing/music-assistant-alexa-api/releases)

Many thanks to [@alams154](https://github.com/alams154) for the original API that this add-on packages.
