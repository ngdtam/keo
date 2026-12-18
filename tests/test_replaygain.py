import subprocess
from pathlib import Path

from mutagen.id3 import TXXX
from mutagen.mp3 import MP3
from mutagen.mp4 import MP4
from mutagen.oggopus import OggOpus
from mutagen.oggvorbis import OggVorbis

from keo.replaygain import (
    has_replaygain_tags,
    measure_loudness,
    parse_ebur128_output,
    tag_replaygain,
    write_replaygain_tags,
)


def test_parse_ebur128_output_reads_summary_block():
    stderr = """
[Parsed_ebur128_0 @ 0x1] t: 10.0  M: -14.2 S: -14.1 I: -14.5 LUFS LRA: 4.2 LU
[Parsed_ebur128_0 @ 0x1] Summary:

  Integrated loudness:
    I:         -14.2 LUFS
    Threshold: -24.5 LUFS

  Loudness range:
    LRA:         4.8 LU
    Threshold: -34.5 LUFS
    LRA low:   -17.1 LUFS
    LRA high:  -12.3 LUFS

  True peak:
    Peak:       -0.6 dBFS
"""
    parsed = parse_ebur128_output(stderr)
    assert parsed is not None
    lufs, peak = parsed
    assert lufs == -14.2
    assert abs(peak - (10 ** (-0.6 / 20.0))) < 1e-6
    assert parse_ebur128_output("no loudness here") is None


def test_measure_loudness_handles_success_and_failure(tmp_path):
    audio = tmp_path / "track.mp3"
    audio.write_bytes(b"mp3")

    def ok_runner(args, **kwargs):
        assert "ebur128=peak=true" in args
        return subprocess.CompletedProcess(
            args,
            0,
            stdout="",
            stderr="Summary:\n  I: -16.0 LUFS\n  Peak: -1.0 dBFS\n",
        )

    res = measure_loudness(audio, runner=ok_runner)
    assert res is not None
    assert res[0] == -16.0

    def fail_runner(args, **kwargs):
        return subprocess.CompletedProcess(args, 1, stdout="", stderr="error")

    assert measure_loudness(audio, runner=fail_runner) is None

    def missing_runner(args, **kwargs):
        raise FileNotFoundError("ffmpeg")

    assert measure_loudness(audio, runner=missing_runner) is None


def test_write_and_detect_replaygain_tags_across_containers(tmp_path, monkeypatch):
    import mutagen

    class FakeMP3(MP3):
        def __init__(self):
            self.tags = _FakeID3()
            self.saved = False

        def save(self):
            self.saved = True

    class _FakeID3(dict):
        def add(self, frame):
            self[f"TXXX:{frame.desc}"] = frame

    class FakeMP4(MP4):
        def __init__(self):
            self.tags = {}
            self.saved = False

        def save(self):
            self.saved = True

    class FakeOggOpus(OggOpus):
        def __init__(self):
            self.tags = {}
            self.saved = False

        def save(self):
            self.saved = True

    class FakeVorbis(OggVorbis):
        def __init__(self):
            self.tags = {}
            self.saved = False

        def save(self):
            self.saved = True

    for name, fake in (
        ("a.mp3", FakeMP3()),
        ("a.m4a", FakeMP4()),
        ("a.opus", FakeOggOpus()),
        ("a.ogg", FakeVorbis()),
    ):
        p = tmp_path / name
        p.write_bytes(b"audio")
        monkeypatch.setattr(mutagen, "File", lambda *_a, _f=fake, **_kw: _f)
        assert has_replaygain_tags(p) is False
        assert write_replaygain_tags(p, -14.0, 0.9) is True
        assert fake.saved is True
        assert has_replaygain_tags(p) is True

    # Verify Opus wrote R128_TRACK_GAIN (-23 - (-14)) * 256 = -2304
    opus_fake = FakeOggOpus()
    p_opus = tmp_path / "b.opus"
    p_opus.write_bytes(b"audio")
    monkeypatch.setattr(mutagen, "File", lambda *_a, **_kw: opus_fake)
    assert write_replaygain_tags(p_opus, -14.0, 0.9) is True
    assert opus_fake.tags["R128_TRACK_GAIN"] == ["-2304"]
    assert opus_fake.tags["REPLAYGAIN_TRACK_GAIN"] == ["-4.00 dB"]


def test_tag_replaygain_skips_when_already_tagged(tmp_path, monkeypatch):
    audio = tmp_path / "song.mp3"
    audio.write_bytes(b"mp3")
    monkeypatch.setattr("keo.replaygain.has_replaygain_tags", lambda p: True)
    called = []
    monkeypatch.setattr(
        "keo.replaygain.measure_loudness",
        lambda p, runner=subprocess.run: called.append(p) or (-15.0, 0.8),
    )
    assert tag_replaygain(audio) is False
    assert called == []


def test_replay_gain_setting_toggle_in_api(client, auth, tmp_path):
    cfg = tmp_path / "keo.toml"
    cfg.write_text('format = "mp3"\nbitrate = "128k"\n', encoding="utf-8")
    client.app.state.services.config_path = cfg
    res = client.post(
        "/api/settings",
        headers=auth,
        json={"name": "replay_gain", "value": "true"},
    )
    assert res.status_code == 200
    assert res.json() == {"ok": True, "name": "replay_gain", "value": "true"}
    settings = client.get("/api/settings", headers=auth).json()
    rg_group = next(g for g in settings["groups"] if g["title"] == "ReplayGain loudness")
    assert any(c["value"] == "true" and c["selected"] is True for c in rg_group["choices"])
