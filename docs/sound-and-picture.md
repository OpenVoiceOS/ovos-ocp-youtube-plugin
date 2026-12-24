# Sound and picture

<!-- agent-hint
covers: which format the plugin picks and why a video request can give sound only
source: ovos_ocp_youtube_plugin/__init__.py, test/test_ydl_format.py, pyproject.toml
generated: no
verify: python3 docs/check_examples.py
see: python.md
-->

This page says which format the plugin picks. It also says why a video request
can give sound only.

## Who asks for a picture

ovos-audio always asks for audio only. ovos-media asks for video when the
playback type of the media entry is `VIDEO`.

## The yt-dlp backend

YouTube often gives the sound and the picture as separate streams. The plugin
returns one stream.

| Request | The plugin returns |
| :--- | :--- |
| Audio | The best format that has no picture |
| Video | The best format with sound and picture, or the best sound-only format when none has both |

The prefix `youtube.channel.live//` ignores the request type. An audio request
gets the same stream as a video request.

## The other backends

- pytube: an audio request gets the audio stream with the highest bit rate. A
  video request gets the stream with sound and picture that has the highest
  resolution.
- Invidious: the backend returns the same stream address for audio and for
  video.

## Limits

- An audio request raises an `IndexError` when a site lists no sound-only
  format
  ([#42](https://github.com/OpenVoiceOS/ovos-ocp-youtube-plugin/issues/42)).
- The plugin installs `yt-dlp`. It does not install `yt-dlp-ejs` or a
  JavaScript runtime.
  [#39](https://github.com/OpenVoiceOS/ovos-ocp-youtube-plugin/issues/39)
  reports that without them, yt-dlp lists no stream with both sound and picture
  for the tested videos. Live streams are not affected.
- With `yt-dlp-ejs` and a JavaScript runtime, YouTube can refuse the stream for
  some seconds after the extraction
  ([#38](https://github.com/OpenVoiceOS/ovos-ocp-youtube-plugin/issues/38)).

---
[← Addresses and results](addresses.md) · [Home](index.md) · [Settings and Python →](python.md)
