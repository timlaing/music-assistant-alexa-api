---
title: Configuration
---

# Configuration

[← Documentation index](index.md)

Open **Web UI → Setup** to edit settings. Values are stored privately in `/data/app-settings.json`. On first start, available legacy Supervisor options and environment values are imported once; web edits take precedence afterwards. Secrets are masked, and leaving a secret field blank keeps its current value. Explicit removal is available for the optional Music Assistant token and Amazon secret. Saving never deploys to Amazon.

## Application settings

| Setting                                    | Description                                                                                                                                                 | Required |
| ------------------------------------------ | ----------------------------------------------------------------------------------------------------------------------------------------------------------- | -------- |
| **Public audio URL**                       | Public HTTPS base URL for Music Assistant streams and local artwork. Required when Music Assistant supplies internal stream URLs.                           | Yes      |
| **Public skill endpoint**                  | Optional public HTTPS skill endpoint override. Blank defaults to the public audio URL origin plus `/ma-alexa-skill/`.                                       | No       |
| **API username**                           | Username Music Assistant uses for this API. Defaults to `ma-local-alexa-api`.                                                                               | Yes      |
| **Replace API password**                   | Password for this API. A random value is generated when left empty; use **Show saved password** to copy it.                                                 | No       |
| **Alexa language**                         | Locale used by guided setup. Defaults to `en-US`; it must match the locale registered to your Echo devices (for example `en-GB` for UK-registered devices). | No       |
| **Skip stream URL validation**             | Skips only the server-side stream reachability check when local routing prevents it. Alexa still needs public HTTPS access.                                 | No       |
| **Music Assistant API URL**                | Optional local Music Assistant API URL, normally `http://<MA-LAN-IP>:8095`, for mapped voice controls.                                                      | No       |
| **Music Assistant access token**           | Access token for the Music Assistant API. Distinct from the add-on API credentials.                                                                         | No       |
| **Show artwork and controls on Echo Show** | Opts into APL artwork and controls on Echo Show devices. Off by default.                                                                                    | No       |

The Music Assistant API URL and access token sit in the **Music Assistant control API** section of the Application settings step; stream validation is under **Advanced connection settings**. The Echo Show option is on the Personal skill step under **Advanced skill settings**.

The skill certificate type and the LWA client ID/secret are managed by the [Skill setup](setup.md) flow.

## Skill ID and endpoint access

The Alexa skill ID is chosen in **Web UI → Setup** when you create or select your personal skill; there is no separate Supervisor configuration option or `SKILL_ID` environment variable to set. Setup persists the deployed skill ID in `/data/skill-deployment.json` and `/data/skill-access.json`, and the skill app checks each Alexa request's `applicationId` against that saved ID before handling it. Completing the guided skill setup therefore restricts the endpoint to your skill and rejects requests for any other skill; until setup completes, skill requests return `503`.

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
