# Settings and Python

<!-- agent-hint
covers: the backend classes, the settings that each one reads, and their values
source: ovos_ocp_youtube_plugin/__init__.py
generated: no
verify: python3 docs/check_examples.py
see: addresses.md
-->

This page is for code that creates a backend class. `mycroft.conf` does not
reach the plugin
([#40](https://github.com/OpenVoiceOS/ovos-ocp-youtube-plugin/issues/40)).

## Example

This code selects the Invidious instance. It needs network access.

```python
from ovos_ocp_youtube_plugin import OCPInvidiousExtractor

extractor = OCPInvidiousExtractor(
    {"youtube": {"invidious_host": "https://video.strongthany.cc"}})
meta = extractor.extract_stream("https://www.youtube.com/watch?v=jNQXAC9IVRw")
print(meta.get("uri"))
```

## Classes

Each class takes a dictionary of settings, with the keys under `youtube`.

| Class | Work | Keys that it reads |
| :--- | :--- | :--- |
| `OCPYoutubeExtractor` | Selects a backend. This is the registered plugin. | `youtube_backend` |
| `OCPYDLExtractor` | yt-dlp | `ydl_backend` |
| `OCPPytubeExtractor` | pytube | none |
| `OCPInvidiousExtractor` | Invidious | `invidious_host`, `proxy_invidious`, `youtube_backend` |
| `OCPYoutubeChannelLiveExtractor` | Channel live streams | `youtube_live_backend`, `youtube_backend` |

`OCPYoutubeExtractor` does not give its settings to the backends that it
selects
([#40](https://github.com/OpenVoiceOS/ovos-ocp-youtube-plugin/issues/40)).
To set a key of a backend, create the class of that backend.

## Keys

| Key | Values | When the key is not set |
| :--- | :--- | :--- |
| `youtube_backend` | `youtube-dl`, `pytube`, `invidious`, `webview` | The yt-dlp backend |
| `youtube_live_backend` | `redirect`, `youtube-dl`, `pytube` | `redirect` |
| `ydl_backend` | `youtube-dl`, `youtube-dlc`, `yt-dlp`, `auto` | `auto` |
| `invidious_host` | The address of an Invidious instance | `https://video.strongthany.cc`, then the instances from `api.invidious.io` |
| `proxy_invidious` | `true`, `false` | `false` |

- `youtube_backend`: the value `youtube-dl` selects the yt-dlp backend.
- `ydl_backend`: this key selects the library, and only on `OCPYDLExtractor`.
  It has no effect on `OCPYoutubeExtractor`. `auto` imports `yt_dlp`, and
  `youtube_dl` when that import fails. The plugin does not install `youtube-dl`
  or `youtube-dlc`. Another value raises a `ValueError`.
- `youtube_backend`: on `OCPYoutubeExtractor`, `invidious` and `webview` both
  select the Invidious backend.
- `youtube_backend`: on `OCPInvidiousExtractor`, `webview` returns the watch
  page of the instance, for a video that is not live.
- `youtube_live_backend`: `youtube-dl` does the same as `redirect`. With
  `pytube`, an address that does not end with `/live` gives a generator of
  dictionaries, one for each live video of the channel.
- `proxy_invidious`: `true` puts `local=true` in the stream address.

## YouTube Music

`OCPYDLExtractor.extract_stream` takes a `video` argument. When the argument is
not given, an address that contains `music.youtube` gets audio only. Other
addresses get video.

## Live videos on Invidious

For a live video, `OCPInvidiousExtractor` returns the YouTube watch address as
`uri`. It returns `playback` with the value 5, which is the web view type.

---
[← Sound and picture](sound-and-picture.md) · [Home](index.md)
