---
title: Skill setup
---

# Skill setup

[← Documentation index](index.md)

The add-on creates and configures your personal Alexa development skill through the **Setup** page. You do not need to import interaction models or build the skill manually in the Alexa Developer Console. One-time **Login with Amazon (LWA) security-profile registration** is still required.

## 1. Prepare the public routes

Configure the public HTTPS skill and audio routes first - see [Networking and reverse proxy](networking.md) - then start the add-on. Open **Web UI** in Home Assistant and select **Set up personal Alexa skill →** on the status page. Setup runs through Home Assistant ingress with no separate app login. For standalone Docker, open `/setup` and sign in with the app credentials.

## 2. Application settings

In **Application settings**, enter the public audio URL and save. In **API credentials**, set or reveal the API username/password that Music Assistant will use.

The **Public skill endpoint** defaults to the audio URL's origin plus `/ma-alexa-skill/`. Override it only when the skill is served from a different public host than your streams - for example streams on `https://streams.example.com` but the skill on `https://alexa.example.com`. Save the endpoint before continuing: the callback URL in the next step is derived from it.

## 3. Register the LWA security profile

In **Connect to Amazon**, open the linked [Login with Amazon console](https://developer.amazon.com/loginwithamazon/console/site/lwa/overview.html) and create a security profile with the Amazon developer account associated with your Echo devices. Copy the generated **Amazon callback URL** from the Setup page - it is derived from the public skill endpoint, not the audio URL - into the profile's **Web Settings → Allowed Return URLs**. It has the form:

```text
https://<public-host>/ma-alexa-skill/setup/oauth/callback
```

## 4. Connect Amazon

Copy the profile's **Client ID** and **Client Secret** into **Connect to Amazon**, select **Save Amazon settings**, then **Connect**. Approve Amazon access and return to Setup; the connection finishes automatically. Allow pop-ups, or use **Continue to Amazon sign-in** if the window does not open. A green tick confirms the connection.

## 5. Select or create the skill

In **Skill setup**, select the developer account and your existing personal skill, or explicitly choose **Create a new personal skill**. Set the Echo's locale and optional Echo Show display.

Under **Advanced skill settings**, choose the certificate type:

| Certificate type       | Use for                                                        |
| ---------------------- | -------------------------------------------------------------- |
| **Trusted**            | A normal CA-issued certificate, such as NPM with Let's Encrypt |
| **Trusted sub-domain** | A wildcard certificate, such as Cloudflare's edge certificate  |
| **File**               | A self-signed development certificate with a public PEM upload |

Select **Save skill settings**.

## 6. Review and deploy

Select **Review settings**, check the skill ID/name, endpoint, locale, certificate and display preference, then select **Deploy approved settings**. This configures the skill, imports and builds the voice model, applies the add-on icon and enables development testing. Saving settings alone does not deploy them. This creates a personal development skill; it is not published to the Alexa Skills Store.

## 7. Connect Music Assistant

In Music Assistant's Alexa player provider:

- **API URL**: `http://<HA-LAN-IP>:5000` (without `/ma`)
- **Basic Auth**: the add-on API username and password from **Setup → API credentials**

Return to **Status** to check URL reachability, then start playback in Music Assistant and address your Echo with the skill's displayed invocation name - `music assistant` in every locale for current releases.

## Notes

- The callback and audio must be publicly reachable. Setup and Status stay private through ingress. Nabu Casa cannot serve the public route - see [Networking and reverse proxy](networking.md#home-assistant-cloud-nabu-casa-is-not-a-public-endpoint).
- With Cloudflare's edge certificate, select **Trusted sub-domain** and redeploy after changing it.
- A skill deployed with an older invocation name (for example `<language> radio`) will not respond to Music Assistant's start command. Redeploy the bundled model and relearn the launch phrase.
