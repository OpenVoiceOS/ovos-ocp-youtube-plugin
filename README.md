# OCP YouTube Plugin

<!-- agent-hint
covers: what the plugin does, how to install it, and where the docs are
source: ovos_ocp_youtube_plugin/__init__.py, pyproject.toml
generated: no
verify: python3 docs/check_examples.py
see: docs/index.md
-->

This [OpenVoiceOS](https://github.com/OpenVoiceOS) plugin turns a YouTube
address into a stream that a media player can open. It is an OCP (OVOS Common
Play) stream extractor. ovos-audio and ovos-media use it before playback.

## Install

```bash
uv pip install --prerelease=allow ovos-ocp-youtube-plugin
```

Use a prerelease, because the stable release on PyPI requires
`ovos-plugin-manager` below 3.0.0.

`ovos-plugin-manager` finds the plugin through the `opm.ocp.extractor` entry
point, with the name `ovos-ocp-youtube-plugin`. You do not add a line to
`mycroft.conf`.

## Addresses it takes

```text
https://www.youtube.com/watch?v=jNQXAC9IVRw
youtube//https://www.youtube.com/watch?v=jNQXAC9IVRw
youtube.channel.live//https://www.youtube.com/@NASA/live
```

A media entry holds one of these addresses as its `uri`. The channel address
after `youtube.channel.live//` must end with `/live`
([#41](https://github.com/OpenVoiceOS/ovos-ocp-youtube-plugin/issues/41)).
[Addresses and results](docs/addresses.md) lists each prefix.

A video request can give sound only. [Sound and picture](docs/sound-and-picture.md)
explains why.

## Settings

No key in `mycroft.conf` changes this plugin. `ovos-plugin-manager` creates
the extractor with no settings
([#40](https://github.com/OpenVoiceOS/ovos-ocp-youtube-plugin/issues/40)).
Code that creates a backend class can pass settings to it. See
[Settings and Python](docs/python.md).

## Documentation

| Page | What you get there |
| :--- | :--- |
| [Addresses and results](docs/addresses.md) | The address forms, the backend for each form, and the returned keys |
| [Sound and picture](docs/sound-and-picture.md) | The format that the plugin picks, and the limits |
| [Settings and Python](docs/python.md) | The backend classes and the settings that they read |
| [OVOS technical manual](https://openvoiceos.github.io/beta-technical-manual/ocp-plugins/) | The stream extractor plugins of OpenVoiceOS |

## Related projects

- [ovos-plugin-manager](https://github.com/OpenVoiceOS/ovos-plugin-manager) loads the stream extractor plugins.
- [ovos-audio](https://github.com/OpenVoiceOS/ovos-audio) asks the extractors for an audio stream.
- [ovos-media](https://github.com/OpenVoiceOS/ovos-media) asks the extractors for an audio or a video stream.

## License

[Apache-2.0](LICENSE)
