# ovos-ocp-youtube-plugin

An OCP stream extractor plugin for OpenVoiceOS. It turns a YouTube address into
a stream that a media player can open.

## Map

| Path | Content |
| :--- | :--- |
| `ovos_ocp_youtube_plugin/__init__.py` | All the code: `OCPYoutubeExtractor` and four backend classes |
| `ovos_ocp_youtube_plugin/config.py` | A settings dictionary that no code reads |
| `ovos_ocp_youtube_plugin/version.py` | The version. The release workflow writes it |
| `pyproject.toml` | Dependencies and the `opm.ocp.extractor` entry point |
| `test/` | pytest suite |
| `docs/` | User documentation. `docs/check_examples.py` compares the tables of prefixes, keys, classes and settings with the code |
| `.github/workflows/` | Calls to the shared workflows of `OpenVoiceOS/gh-automations`. `conventional-label.yml` runs the action `bcoe/conventional-release-labels` |

## Test and lint

`build-tests.yml` builds the package, installs the wheel and runs `pytest` on
`test/`:

```bash
uv build
uv pip install --python .venv/bin/python --prerelease=allow dist/*.whl pytest
.venv/bin/pytest test/ -v
```

`lint.yml` runs ruff:

```bash
ruff check . --exclude _gh_automations
```

`opm-check.yml` loads the entry point `ovos-ocp-youtube-plugin` and validates
the plugin interface.

To check the docs tables:

```bash
python3 docs/check_examples.py
```

## Rules that the tests enforce

- The entry point group is `opm.ocp.extractor`. `ovos.ocp.extractor` is not
  in `pyproject.toml` (`test/test_extractor.py`).
- `supported_seis` of `OCPYoutubeExtractor` is `youtube`, `ydl`,
  `youtube.channel.live`, `pytube`, `invidious`, in this order
  (`test/test_extractor.py`).
- `length` is in milliseconds. It is absent when yt-dlp gives no duration
  (`test/test_length.py`).
- The package imports without `tutubo.pytube` (`test/test_tutubo_compat.py`).
- With split streams only, a video request gets the best audio stream
  (`test/test_ydl_format.py`).

## Facts that the code does not show

- The loader in `ovos-plugin-manager` calls `OCPYoutubeExtractor()` with no
  settings.
- `init_extractors` creates the four backends once, at import, with no
  settings.
- The release workflow writes `CHANGELOG.md`.
