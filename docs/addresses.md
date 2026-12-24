# Addresses and results

<!-- agent-hint
covers: which addresses the plugin takes, which backend gets each one, and which keys come back
source: ovos_ocp_youtube_plugin/__init__.py
generated: no
verify: python3 docs/check_examples.py
see: sound-and-picture.md
-->

This page says which addresses the plugin takes and which backend gets each
one. It also lists the keys that come back.

## Example

This code uses the same loader as ovos-audio and ovos-media. It needs network
access.

```python
from ovos_plugin_manager.ocp import load_stream_extractors

extractors = load_stream_extractors()
meta = extractors.extract_stream(
    "youtube//https://www.youtube.com/watch?v=jNQXAC9IVRw", video=False)
print(meta["uri"])
```

## Address forms

An address can start with a prefix and `//`. The prefix selects the backend.

| Prefix | Text after the prefix | Backend |
| :--- | :--- | :--- |
| `youtube//` | A YouTube video or playlist address | yt-dlp |
| `ydl//` | An address that yt-dlp supports | yt-dlp |
| `youtube.channel.live//` | A channel address that ends with `/live` | yt-dlp |
| `pytube//` | A YouTube video address | pytube |
| `invidious//` | A YouTube `watch?v=` address | Invidious |

An address with no prefix also goes to yt-dlp when it contains `youtube.com/`
or `youtu.be/`. This includes YouTube Music addresses.

ovos-media answers the bus message `ovos.common_play.SEI.get` with the
prefixes of all installed extractors. This plugin sends and receives no bus
message.

## Returned keys

`uri` holds the stream address. `length` is in milliseconds.

| Backend | Keys |
| :--- | :--- |
| yt-dlp | `uri`, `title`, `artist`, `is_live`, `image`, `url`, `duration`, `length` |
| pytube | `uri`, `url`, `title`, `artist`, `author`, `image`, `length` |
| Invidious | `uri`, `title`, `image`, `length`, `playback` |

- yt-dlp: `image`, `url`, `duration` and `length` are present only when yt-dlp
  gives the value. `duration` is the value from yt-dlp, in seconds.
- Invidious: when code calls `OCPInvidiousExtractor` directly, a live video
  gets `playback` and no `length`. The loader of `ovos-plugin-manager` also
  gives the YouTube address of that video to yt-dlp. The yt-dlp keys then
  replace the Invidious keys. When yt-dlp fails, the Invidious keys come back.

The yt-dlp and pytube backends split a title that contains `:`, `|` or `-`.
The text before the separator is the artist, and the rest is the title. They
also remove marks such as `(Official Video)` from that title. Without a
separator, the artist is the uploader or the author of the video.

## Playlists

For a playlist address, the stream is the first entry of the playlist. The
title and the artist come from the data of the playlist. The result for a
YouTube playlist has no `image`.

## Channel live streams

The address must end with `/live`. An address without `/live` raises a
`TypeError`
([#41](https://github.com/OpenVoiceOS/ovos-ocp-youtube-plugin/issues/41)).

## Invidious instances

The loader creates the plugin with no settings. Thus the Invidious backend
tries `https://video.strongthany.cc` first. After that, it tries the instances
that `api.invidious.io` lists. For a video that is not live, the stream address
is on the instance that answers.

## When the extraction fails

When a backend raises an error, `ovos-plugin-manager` logs the failure. It
then returns the address that it got, as `uri`.

---
[Home](index.md) · [Sound and picture →](sound-and-picture.md)
