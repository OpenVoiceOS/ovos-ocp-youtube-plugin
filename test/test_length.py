"""OVOS-OCP-1 section 4.5: ``length`` counts in milliseconds."""
import json
import sys
from types import SimpleNamespace

import pytest
import requests

from ovos_ocp_youtube_plugin import OCPInvidiousExtractor, OCPYDLExtractor

PAGE = "https://www.youtube.com/watch?v=jNQXAC9IVRw"


@pytest.fixture
def ydl_extract(monkeypatch):
    def run(**info):
        class YoutubeDL:
            def __init__(self, options):
                pass

            def __enter__(self):
                return self

            def __exit__(self, *exc_info):
                pass

            def extract_info(self, url, download):
                return {"title": "Me at the zoo", "url": "https://media.example/18", **info}

        monkeypatch.setitem(sys.modules, "yt_dlp",
                            SimpleNamespace(YoutubeDL=YoutubeDL))
        return OCPYDLExtractor().extract_stream(PAGE)

    return run


@pytest.mark.xfail(strict=True, raises=AssertionError, reason="ovos-ocp-youtube-plugin#37")
def test_invidious_length_is_in_milliseconds(monkeypatch):
    video = {"title": "Me at the zoo", "lengthSeconds": 19, "liveNow": False,
             "videoThumbnails": [{"url": "/vi/jNQXAC9IVRw/maxres.jpg"}]}
    monkeypatch.setattr(requests, "get",
                        lambda url, timeout: SimpleNamespace(text=json.dumps(video)))
    extractor = OCPInvidiousExtractor({"youtube": {"invidious_host": "http://invidious.example"}})
    assert extractor.extract_stream(PAGE)["length"] == 19000


@pytest.mark.xfail(strict=True, raises=KeyError, reason="ovos-ocp-youtube-plugin#37")
@pytest.mark.parametrize("seconds, milliseconds", [(19, 19000), (19.5, 19500)])
def test_yt_dlp_length_is_in_milliseconds(ydl_extract, seconds, milliseconds):
    assert ydl_extract(duration=seconds)["length"] == milliseconds


@pytest.mark.parametrize("info", [{}, {"duration": None, "is_live": True}])
def test_an_unknown_length_is_left_out(ydl_extract, info):
    # a caller keeps the length that it already has
    assert "length" not in ydl_extract(**info)
