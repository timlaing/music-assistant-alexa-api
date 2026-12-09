---
title: Configuration
---

# Configuration

[← Documentation index](index.md)

Open **Web UI → Setup** to edit settings. Values are stored privately in `/data/app-settings.json`. On first start, available legacy Supervisor options and environment values are imported once; web edits take precedence afterwards. Secrets are masked, and leaving a secret field blank keeps its current value. Explicit removal is available for the optional Music Assistant token and Amazon secret. Saving never deploys to Amazon.

## Application settings

| Setting                             | Description                                                                                                                                                 | Required |
| ----------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------- | -------- |
| **Music Assistant Hostname**        | Public HTTPS base URL for Music Assistant streams and local artwork. Required when Music Assistant supplies internal stream URLs.                           | Yes      |
| **Alexa Skill Hostname**            | Optional public HTTPS skill endpoint override. Blank defaults to the public audio URL origin plus `/ma-alexa-skill/`.                                       | No       |
| **API Username**                    | Username Music Assistant uses for this API. Defaults to `ma-local-alexa-api`.                                                                               | Yes      |
| **API Password**                    | Password for this API. A random value is generated when left empty; use **Show current API password** to copy it.                                           | No       |
| **Alexa Skill Locale**              | Locale used by guided setup. Defaults to `en-US`; it must match the locale registered to your Echo devices (for example `en-GB` for UK-registered devices). | No       |
| **Skip Stream URL Validation**      | Skips only the server-side stream reachability check when local routing prevents it. Alexa still needs public HTTPS access.                                 | No       |
| **Music Assistant Control API URL** | Optional local Music Assistant API URL, normally `http://<MA-LAN-IP>:8095`, for mapped voice controls.                                                      | No       |
| **Music Assistant API Token**       | Access token for the Music Assistant control API. Distinct from the add-on API credentials.                                                                 | No       |
| **Enable Echo Show Display**        | Opts into APL artwork and controls on Echo Show devices. Defaults to false.                                                                                 | No       |

The skill certificate type and the LWA client ID/secret are managed by the [Skill setup](setup.md) flow.

## Credentials

- The add-on API username and password are separate from Music Assistant's own credentials. Music Assistant's Alexa player provider uses them for Basic Auth against `/ma` and `/alexa`.
- Changing the API credentials requires updating Music Assistant's Alexa provider.
- Changing Amazon credentials requires reconnecting Amazon in Setup.

## Migration from older releases

The add-on keeps a legacy Supervisor schema with migration-only labels so existing configurations survive upgrades. Settings are imported once into `/data/app-settings.json`; all later edits belong in ingress Setup, and edits to the legacy fields are ignored. The unused AWS region option has been removed.

## Data

| Path                          | Contents                               |
| ----------------------------- | -------------------------------------- |
| `/data/app-settings.json`     | Application settings and credentials   |
| `/data/.ask`                  | Amazon (ASK) credentials               |
| `/data/device_players.json`   | Echo → Music Assistant player mappings |
| `/data/skill-deployment.json` | Personal skill deployment state        |
