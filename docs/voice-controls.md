---
title: Voice controls and Echo Show
---

# Voice controls and Echo Show

[← Documentation index](index.md)

## Optional Music Assistant control API

Set **Music Assistant API URL** (normally `http://<MA-LAN-IP>:8095`) and **Music Assistant access token** in the **Music Assistant control API** section of **Web UI → Setup → Application settings**. They are optional for basic playback and distinct from the public stream URL.

Without them:

- the status page's **Now playing** and **Alexa players** checks stay **Unknown**;
- the Devices page lists no Music Assistant players;
- voice pause/resume/stop no longer synchronizes Music Assistant's player state (Alexa's own AudioPlayer controls still work, but Music Assistant's state drifts);
- the skill cannot recover an expired one-shot stream URL. Basic playback still works.

## Map Echo devices to players

From the add-on Web UI, open the **Devices** page, trigger a skill request from each Echo, and pair its opaque Alexa device ID with the actual Music Assistant **player_id** - not the player display name. Mappings persist at `/data/device_players.json` across add-on upgrades.

With a mapping in place:

- **next**, **previous** and **start over** route to the mapped Music Assistant player;
- **pause**, **stop** and **resume** also synchronize the mapped player, while retaining Alexa AudioPlayer handling and one-shot suppression of commands echoed back by Music Assistant.

## Echo Show display

Select **Show artwork and controls on Echo Show** on the **Personal skill** step to opt into APL artwork and controls. It is off by default and applies to Echo Show devices only.

> **Known issue (#118):** with this option enabled, the APL `Video` component (ExoPlayer) can drop Music Assistant's unbounded live MP3 flow stream after a fraction of a second on some Echo Show devices, causing playback to loop/restart until Music Assistant gives up. Leave the option off (the default) unless you are testing APL. The follow-up is to add `AudioItemMetadata` to the normal `AudioPlayer.Play` directive so artwork and track text still appear on screen with APL off.

## Stream URL validation

**Skip Stream URL Validation** stays false unless local routing prevents the add-on container from checking a stream that the Echo can still reach publicly.
