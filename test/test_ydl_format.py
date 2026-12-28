"""The format choice of the yt-dlp backend, with the real yt-dlp selector and no network."""
import pytest
import yt_dlp

from ovos_ocp_youtube_plugin import OCPYDLExtractor

PAGE = "https://www.youtube.com/watch?v=jNQXAC9IVRw"


def _format(format_id, acodec, vcodec, **extra):
    return {"format_id": format_id, "ext": "mp4", "protocol": "https",
            "url": f"https://media.example/{format_id}",
            "acodec": acodec, "vcodec": vcodec, **extra}


# The split streams that YouTube lists when yt-dlp cannot solve its JavaScript challenge.
AUDIO_LOW = _format("139", "mp4a.40.5", "none", abr=48)
AUDIO_HIGH = _format("251", "opus", "none", abr=128)
VIDEO_ONLY = _format("137", "none", "avc1.640028", height=1080, vbr=4000)
# One stream with both sound and picture.
MUXED = _format("18", "mp4a.40.2", "avc1.42001E", height=360, tbr=500)


@pytest.fixture
def extract(monkeypatch):
    def run(formats, video):
        info = {"id": "jNQXAC9IVRw", "title": "Me at the zoo", "extractor": "youtube",
                "webpage_url": PAGE, "formats": [dict(f) for f in formats]}
        monkeypatch.setattr(
            yt_dlp.YoutubeDL, "extract_info",
            lambda self, url, download=True: self.process_ie_result(info, download=download))
        return OCPYDLExtractor().extract_stream(PAGE, video=video)

    return run


@pytest.mark.parametrize("video", [True, False])
def test_split_streams_give_the_best_audio(extract, video):
    meta = extract([AUDIO_LOW, AUDIO_HIGH, VIDEO_ONLY], video)
    assert meta["uri"] == AUDIO_HIGH["url"]
    assert meta["title"] == "Me at the zoo"


def test_video_request_prefers_the_stream_with_sound_and_picture(extract):
    meta = extract([AUDIO_LOW, AUDIO_HIGH, VIDEO_ONLY, MUXED], video=True)
    assert meta["uri"] == MUXED["url"]


def test_audio_request_skips_the_stream_with_a_picture(extract):
    meta = extract([AUDIO_LOW, AUDIO_HIGH, VIDEO_ONLY, MUXED], video=False)
    assert meta["uri"] == AUDIO_HIGH["url"]


def test_audio_request_falls_back_to_sound_and_picture(extract):
    meta = extract([MUXED, VIDEO_ONLY], video=False)
    assert meta["uri"] == MUXED["url"]


def test_extension_preference_cannot_select_a_silent_stream():
    meta = {"formats": [MUXED, dict(VIDEO_ONLY, ext="webm")]}
    uri = OCPYDLExtractor._select_ydl_format(meta, audio_only=True, preferred_ext="webm")
    assert uri == MUXED["url"]


def test_no_stream_has_audio():
    with pytest.raises(ValueError, match="audio"):
        OCPYDLExtractor._select_ydl_format({"formats": [VIDEO_ONLY]}, audio_only=True)
