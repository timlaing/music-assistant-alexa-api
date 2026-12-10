---
title: Installation
---

# Installation

[← Documentation index](index.md)

## Add the repository

1. In Home Assistant, open **Settings → Add-ons → Add-on store**.
2. Select **⋮ → Repositories**, paste `https://github.com/timlaing/music-assistant-alexa-api` and select **Add**.
3. Install **Music Assistant Alexa API add-on** from the store. It is available for **aarch64** and **amd64**.

[![Open your Home Assistant instance and show the add add-on repository dialog with a specific repository URL pre-filled.](https://my.home-assistant.io/badges/supervisor_add_addon_repository.svg)](https://my.home-assistant.io/redirect/supervisor_add_addon_repository/?repository_url=https://github.com/timlaing/music-assistant-alexa-api)

## Before you start

- **Music Assistant** must already be installed and running, with the Alexa player provider available.
- You need an **Amazon developer account** (the same Amazon account family as your Echo devices is easiest) to register the personal skill.
- You need a **public HTTPS hostname** you control. Home Assistant Cloud (Nabu Casa) cannot serve this add-on's public endpoints - see [Networking and reverse proxy](networking.md).

## Configure

All application settings are edited in the add-on's **Web UI → Setup** through Home Assistant ingress; no separate app login is needed. The add-on's Configuration tab holds legacy Supervisor fields that are imported once on first start and ignored afterwards.

Continue with [Skill setup](setup.md).

## Where data is stored

Settings and state persist across add-on upgrades:

| Path                          | Contents                               |
| ----------------------------- | -------------------------------------- |
| `/data/app-settings.json`     | Application settings and credentials   |
| `/data/.ask`                  | Amazon (ASK) credentials               |
| `/data/device_players.json`   | Echo → Music Assistant player mappings |
| `/data/skill-deployment.json` | Personal skill deployment state        |

Include `/data` in your backups. Secrets are masked in the UI; use the explicit reveal or remove actions to change them.
