import os
import subprocess
from pathlib import Path

import pytest

from keo.youtube_dl import (
    DownloadResult,
    build_yt_dlp_args,
    download_youtube_audio,
    sanitize_filename,
    write_tags,
)


def test_sanitize_filename():
    assert sanitize_filename("Artist / Name: Track?") == "Artist _ Name_ Track_"
    assert sanitize_filename('A<B>C"D|E') == "A_B_C_D_E"


def test_build_yt_dlp_args_default(tmp_path):
    music_dir = tmp_path / "music"
    args = build_yt_dlp_args("abc1234", "Low G", "An Thần", music_dir, audio_format="mp3")
    assert "yt-dlp" in args[0]
    assert "--no-quiet" in args
    assert "--extract-audio" in args
    assert "--audio-format" in args
    assert "mp3" in args
    assert "-f" not in args
    assert args[args.index("--audio-quality") + 1] == "0"
    assert str(music_dir / "Low G" / "Singles" / "An Thần.%(ext)s") in args
    assert "https://www.youtube.com/watch?v=abc1234" == args[-1]
    assert "--cookies" not in args


def test_build_yt_dlp_args_with_cookies(tmp_path):
    music_dir = tmp_path / "music"
    cookie_file = tmp_path / "cookies.txt"
    cookie_file.write_text("# Netscape HTTP Cookie File", encoding="utf-8")
    args = build_yt_dlp_args(
        "xyz789", "Artist", "Title", music_dir, audio_format="opus", cookie_file=str(cookie_file)
    )
    assert args[args.index("-f") + 1] == "bestaudio[acodec=opus]/bestaudio"
    assert "--audio-format" in args
    assert "opus" in args
    assert args[args.index("--audio-quality") + 1] == "0"
    assert "--cookies" in args
    assert str(cookie_file) in args


def test_build_yt_dlp_args_prefers_native_m4a_and_honors_bitrate(tmp_path):
    music_dir = tmp_path / "music"
    for b in ("disable", "auto"):
        args = build_yt_dlp_args(
            "abc1234", "Artist", "Title", music_dir, audio_format="m4a", bitrate=b
        )
        assert args[args.index("-f") + 1] == "bestaudio[ext=m4a]/bestaudio"
        assert args[args.index("--audio-quality") + 1] == "256K"

    args_192 = build_yt_dlp_args(
        "abc1234", "Artist", "Title", music_dir, audio_format="m4a", bitrate="192k"
    )
    assert args_192[args_192.index("--audio-quality") + 1] == "192k"

    args_level = build_yt_dlp_args(
        "abc1234", "Artist", "Title", music_dir, audio_format="mp3", bitrate="2"
    )
    assert "-f" not in args_level
    assert args_level[args_level.index("--audio-quality") + 1] == "2"


def test_download_youtube_audio_success(tmp_path):
    music_dir = tmp_path / "music"
    calls = []

    def fake_runner(args, **kwargs):
        calls.append((args, kwargs))
        return subprocess.CompletedProcess(args, 0, stdout="[ExtractAudio] Destination: song.mp3", stderr="")

    res = download_youtube_audio("abc123", "Artist", "Song", music_dir, runner=fake_runner)
    assert res.ok is True
    assert "[ExtractAudio]" in res.output
    assert len(calls) == 1


def test_download_youtube_audio_failure(tmp_path):
    music_dir = tmp_path / "music"

    def fake_runner(args, **kwargs):
        return subprocess.CompletedProcess(args, 1, stdout="", stderr="ERROR: Video unavailable")

    res = download_youtube_audio("abc123", "Artist", "Song", music_dir, runner=fake_runner)
    assert res.ok is False
    assert "Video unavailable" in res.output


def test_download_youtube_audio_timeout(tmp_path):
    music_dir = tmp_path / "music"

    def fake_runner(args, **kwargs):
        raise subprocess.TimeoutExpired(args, 10)

    res = download_youtube_audio("abc123", "Artist", "Song", music_dir, runner=fake_runner)
    assert res.ok is False
    assert "timed out" in res.output


def test_build_yt_dlp_args_uses_output_template_and_max_length(tmp_path):
    music_dir = tmp_path / "music"
    args = build_yt_dlp_args(
        "abc1234",
        "Low G",
        "An Thần",
        music_dir,
        audio_format="mp3",
        output_template="{title} [{artists}].{output-ext}",
        max_filename_length=12,
    )
    out_arg = args[args.index("-o") + 1]
    assert out_arg.startswith(str(music_dir) + os.sep)
    assert out_arg.endswith(".%(ext)s")
    stem = Path(out_arg).stem
    assert stem == "An Thần [Low"


def test_write_tags_sets_artist_and_title_and_ignores_bad_files(tmp_path, monkeypatch):
    bad = tmp_path / "bad.mp3"
    bad.write_bytes(b"not-audio")
    write_tags(bad, artist="Đen", title="Lối Nhỏ")  # must not raise

    fake_tags = {}

    class FakeAudio:
        tags = fake_tags
        def save(self):
            fake_tags["_saved"] = True

    import mutagen
    monkeypatch.setattr(mutagen, "File", lambda p, easy=True: FakeAudio())
    write_tags(
        bad,
        artist="Đen",
        title="Lối Nhỏ",
        album="Show Của Đen",
        album_artist="Đen",
        track_number=3,
        disc_number=1,
    )
    assert fake_tags["artist"] == ["Đen"]
    assert fake_tags["title"] == ["Lối Nhỏ"]
    assert fake_tags["album"] == ["Show Của Đen"]
    assert fake_tags["albumartist"] == ["Đen"]
    assert fake_tags["tracknumber"] == ["3"]
    assert fake_tags["discnumber"] == ["1"]
    assert fake_tags["_saved"] is True


def test_write_tags_is_noop_when_all_fields_empty(tmp_path, monkeypatch):
    audio = tmp_path / "empty.mp3"
    audio.write_bytes(b"audio")
    called = []
    import mutagen
    monkeypatch.setattr(mutagen, "File", lambda *a, **kw: called.append(a))

    write_tags(audio, artist="", title="", album="", album_artist="", track_number=0, disc_number=None)
    assert called == []


def test_build_yt_dlp_args_supports_artist_subfolder_template(tmp_path):
    music_dir = tmp_path / "music"
    args = build_yt_dlp_args(
        "abc1234",
        "Low G",
        "An Thần",
        music_dir,
        audio_format="mp3",
        output_template="{artist}/{title}.{output-ext}",
    )
    out_arg = args[args.index("-o") + 1]
    assert out_arg == str(music_dir / "Low G" / "An Thần.%(ext)s")


def test_build_yt_dlp_args_uses_ytsearch_for_synthetic_dz_id(tmp_path):
    music_dir = tmp_path / "music"
    assert build_yt_dlp_args("dz:rec1", "Artist", "Title", music_dir)[-1] == "ytsearch1:Artist - Title"
    assert build_yt_dlp_args("dz:998877", "Artist", "Title", music_dir)[-1] == "ytsearch1:Artist - Title"


def test_fetch_lrclib_lrc_queries_synced_lyrics_and_handles_misses():
    import io
    import json
    from keo.youtube_dl import fetch_lrclib_lrc

    seen = []

    class FakeResp(io.BytesIO):
        def __enter__(self):
            return self

        def __exit__(self, *exc):
            return False

    def fake_opener(req, timeout=0):
        seen.append((req.full_url, dict(req.header_items()), timeout))
        return FakeResp(json.dumps({"syncedLyrics": "[00:01.00] Line one"}).encode("utf-8"))

    lrc = fetch_lrclib_lrc("Đen", "Lối Nhỏ", album="Show", duration=245.6, opener=fake_opener)
    assert lrc == "[00:01.00] Line one\n"
    url, headers, timeout = seen[0]
    assert "artist_name=%C4%90en" in url
    assert "track_name=L%E1%BB%91i+Nh%E1%BB%8F" in url
    assert "album_name=Show" in url
    assert "duration=246" in url
    assert "User-agent" in headers
    assert timeout > 0

    def failing_opener(req, timeout=0):
        raise OSError("offline")

    assert fetch_lrclib_lrc("Đen", "Lối Nhỏ", opener=failing_opener) is None
    assert fetch_lrclib_lrc("", "Lối Nhỏ", opener=fake_opener) is None


def test_build_yt_dlp_args_uses_music_youtube_with_cookies_and_honors_skip_album_art(tmp_path):
    music_dir = tmp_path / "music"
    cookie_file = tmp_path / "cookies.txt"
    cookie_file.write_text("# Netscape HTTP Cookie File", encoding="utf-8")

    args = build_yt_dlp_args(
        "vid123",
        "Artist",
        "Title",
        music_dir,
        cookie_file=str(cookie_file),
        skip_album_art=True,
    )
    assert args[-1] == "https://music.youtube.com/watch?v=vid123"
    assert "--embed-thumbnail" not in args


def test_fetch_lrclib_lyrics_returns_synced_and_plain():
    import io
    import json
    from keo.youtube_dl import fetch_lrclib_lyrics

    class FakeResp(io.BytesIO):
        def __enter__(self):
            return self

        def __exit__(self, *exc):
            return False

    def both_opener(req, timeout=0):
        return FakeResp(
            json.dumps({"syncedLyrics": "[00:01.00] Line", "plainLyrics": "Line"}).encode("utf-8")
        )

    assert fetch_lrclib_lyrics("Đen", "Lối Nhỏ", opener=both_opener) == ("[00:01.00] Line\n", "Line\n")

    def plain_only_opener(req, timeout=0):
        return FakeResp(json.dumps({"syncedLyrics": "", "plainLyrics": "Plain only"}).encode("utf-8"))

    assert fetch_lrclib_lyrics("Đen", "Lối Nhỏ", opener=plain_only_opener) == (None, "Plain only\n")
    assert fetch_lrclib_lyrics("", "Lối Nhỏ", opener=both_opener) == (None, None)


def test_embed_cover_art_supports_containers_and_guards_invalid_inputs(tmp_path, monkeypatch):
    import io
    import mutagen
    from mutagen.flac import FLAC
    from mutagen.mp3 import MP3
    from mutagen.mp4 import MP4, MP4Cover
    from mutagen.oggopus import OggOpus
    from keo.youtube_dl import MAX_COVER_BYTES, embed_cover_art

    audio = tmp_path / "song.m4a"
    audio.write_bytes(b"audio")

    class FakeResp(io.BytesIO):
        def __enter__(self):
            return self

        def __exit__(self, *exc):
            return False

    assert embed_cover_art(audio, "ftp://example.com/a.jpg") is False
    assert embed_cover_art(audio, "https://example.com/a.jpg", opener=lambda r, timeout=0: (_ for _ in ()).throw(OSError("net"))) is False
    assert embed_cover_art(audio, "https://example.com/big.jpg", opener=lambda r, timeout=0: FakeResp(b"x" * (MAX_COVER_BYTES + 1))) is False

    png_bytes = b"\x89PNG\r\n\x1a\n" + b"png-data"
    jpg_bytes = b"\xff\xd8\xff" + b"jpg-data"

    class FakeMP4(MP4):
        def __init__(self):
            self.tags = {}
            self.saved = False

        def save(self, *a, **kw):
            self.saved = True

    class FakeMP3(MP3):
        def __init__(self):
            from mutagen.id3 import ID3
            self.tags = ID3()
            self.saved = False

        def save(self, *a, **kw):
            self.saved = True

    class FakeFLAC(FLAC):
        def __init__(self):
            self.tags = {}
            self._pics = []
            self.saved = False

        def clear_pictures(self):
            self._pics.clear()

        def add_picture(self, pic):
            self._pics.append(pic)

        def save(self, *a, **kw):
            self.saved = True

    class FakeOpus(OggOpus):
        def __init__(self):
            self.tags = {}
            self.saved = False

        def save(self, *a, **kw):
            self.saved = True

    mp4 = FakeMP4()
    monkeypatch.setattr(mutagen, "File", lambda *a, **kw: mp4)
    assert embed_cover_art(audio, "https://cdn.example/c.png", opener=lambda r, timeout=0: FakeResp(png_bytes)) is True
    assert mp4.saved is True
    assert mp4.tags["covr"][0].imageformat == MP4Cover.FORMAT_PNG
    assert bytes(mp4.tags["covr"][0]) == png_bytes

    mp3 = FakeMP3()
    monkeypatch.setattr(mutagen, "File", lambda *a, **kw: mp3)
    assert embed_cover_art(audio, "https://cdn.example/c.jpg", opener=lambda r, timeout=0: FakeResp(jpg_bytes)) is True
    assert mp3.saved is True
    apics = mp3.tags.getall("APIC")
    assert len(apics) == 1 and apics[0].mime == "image/jpeg" and apics[0].data == jpg_bytes

    flac = FakeFLAC()
    monkeypatch.setattr(mutagen, "File", lambda *a, **kw: flac)
    assert embed_cover_art(audio, "https://cdn.example/c.jpg", opener=lambda r, timeout=0: FakeResp(jpg_bytes)) is True
    assert flac.saved is True and len(flac._pics) == 1 and flac._pics[0].data == jpg_bytes

    opus = FakeOpus()
    monkeypatch.setattr(mutagen, "File", lambda *a, **kw: opus)
    assert embed_cover_art(audio, "https://cdn.example/c.png", opener=lambda r, timeout=0: FakeResp(png_bytes)) is True
    assert opus.saved is True and "metadata_block_picture" in opus.tags


def test_embed_lyrics_supports_containers_and_ignores_blank_or_bad(tmp_path, monkeypatch):
    import mutagen
    from mutagen.id3 import ID3
    from mutagen.mp3 import MP3
    from mutagen.mp4 import MP4
    from mutagen.oggopus import OggOpus
    from keo.youtube_dl import embed_lyrics

    audio = tmp_path / "song.m4a"
    audio.write_bytes(b"not-audio")
    assert embed_lyrics(audio, "   ") is False
    assert embed_lyrics(audio, "Line 1\n") is False

    class FakeMP4(MP4):
        def __init__(self):
            self.tags = {}
            self.saved = False

        def save(self, *a, **kw):
            self.saved = True

    class FakeMP3(MP3):
        def __init__(self):
            self.tags = ID3()
            self.saved = False

        def save(self, *a, **kw):
            self.saved = True

    class FakeOpus(OggOpus):
        def __init__(self):
            self.tags = {}
            self.saved = False

        def save(self, *a, **kw):
            self.saved = True

    mp4 = FakeMP4()
    monkeypatch.setattr(mutagen, "File", lambda *a, **kw: mp4)
    assert embed_lyrics(audio, "Line 1\n") is True
    assert mp4.tags["\xa9lyr"] == ["Line 1\n"] and mp4.saved is True

    mp3 = FakeMP3()
    monkeypatch.setattr(mutagen, "File", lambda *a, **kw: mp3)
    assert embed_lyrics(audio, "Line 2\n") is True
    assert mp3.tags.getall("USLT")[0].text == "Line 2\n" and mp3.saved is True

    opus = FakeOpus()
    monkeypatch.setattr(mutagen, "File", lambda *a, **kw: opus)
    assert embed_lyrics(audio, "Line 3\n") is True
    assert opus.tags["lyrics"] == ["Line 3\n"] and opus.saved is True


def test_build_yt_dlp_args_wires_sponsorblock_restrict_proxy_ffmpeg_and_extra_args(tmp_path):
    music_dir = tmp_path / "music"
    args = build_yt_dlp_args(
        "vid123",
        "Artist",
        "Title",
        music_dir,
        sponsor_block=True,
        restrict="strict",
        proxy="http://127.0.0.1:8888",
        ffmpeg_args="-b:a 192k",
        yt_dlp_args="--force-ipv4 --sleep-interval 1",
    )
    assert "--sponsorblock-remove" in args
    assert args[args.index("--sponsorblock-remove") + 1] == "music_offtopic"
    assert "--restrict-filenames" in args
    assert args[args.index("--proxy") + 1] == "http://127.0.0.1:8888"
    assert args[args.index("--postprocessor-args") + 1] == "ffmpeg:-b:a 192k"
    assert "--force-ipv4" in args
    assert "--sleep-interval" in args and "1" in args


def test_format_output_template_album_track_and_fallbacks(tmp_path):
    from keo.youtube_dl import format_output_template, resolve_yt_dlp_output

    tpl = "{album-artist}/{album}/{track-number} - {title}.{output-ext}"
    assert (
        format_output_template(
            tpl,
            "Đen, JustaTee",
            "Lối Nhỏ",
            album="Show Của Đen",
            album_artist="Đen",
            track_number=3,
            disc_number=1,
        )
        == "Đen/Show Của Đen/03 - Lối Nhỏ.%(ext)s"
    )
    # Missing album_artist -> artist; missing album -> Singles; missing track -> separator collapsed
    assert (
        format_output_template(tpl, "Low G", "An Thần")
        == "Low G/Singles/An Thần.%(ext)s"
    )
    # Missing disc_number collapses its separator while keeping track_number
    assert (
        format_output_template(
            "{album-artist}/{album}/{disc-number}-{track-number} - {title}.{output-ext}",
            "Artist",
            "Track",
            album="Album.",
            track_number=5,
            disc_number=None,
        )
        == "Artist/Album/05 - Track.%(ext)s"
    )

    music_dir = tmp_path / "music"
    args = build_yt_dlp_args(
        "vid123",
        "Đen, JustaTee",
        "Lối Nhỏ",
        music_dir,
        album="Show Của Đen",
        album_artist="Đen",
        track_number=3,
        output_template=tpl,
    )
    expected = music_dir / "Đen" / "Show Của Đen" / "03 - Lối Nhỏ.m4a"
    assert args[args.index("-o") + 1] == str(expected.with_suffix(".%(ext)s"))

    expected.parent.mkdir(parents=True)
    expected.write_bytes(b"audio")
    resolved = resolve_yt_dlp_output(
        "",
        music_dir,
        artist="Đen, JustaTee",
        title="Lối Nhỏ",
        album="Show Của Đen",
        album_artist="Đen",
        track_number=3,
        audio_format="m4a",
        output_template=tpl,
    )
    assert resolved == expected


def test_write_tags_writes_year_and_genre(tmp_path, monkeypatch):
    import types
    import mutagen
    from keo.youtube_dl import write_tags

    saved = []

    class FakeAudio:
        def __init__(self):
            self.tags = {}

        def save(self):
            saved.append(dict(self.tags))

    fake = FakeAudio()
    monkeypatch.setattr(mutagen, "File", lambda *a, **kw: fake)
    audio = tmp_path / "song.m4a"
    audio.write_bytes(b"m4a")
    write_tags(audio, artist="SOOBIN", title="Heyyy", year="2024", genre="Pop")
    assert saved == [
        {
            "artist": ["SOOBIN"],
            "title": ["Heyyy"],
            "date": ["2024"],
            "genre": ["Pop"],
        }
    ]


def test_lyrics_helpers_read_save_and_clear(tmp_path, monkeypatch):
    import mutagen
    from mutagen.mp4 import MP4
    from keo.core.media_read import is_synced_lrc, read_lyrics, strip_lrc_timestamps
    from keo.youtube_dl import save_lyrics

    assert is_synced_lrc("[00:01.20] Baby\n[00:03.40] Wait") is True
    assert is_synced_lrc("Plain lyrics only") is False
    assert strip_lrc_timestamps("[ar:ILLIT]\n[00:01.20] Baby\n[00:03.40] Wait") == "Baby\nWait"

    class FakeMP4(MP4):
        def __init__(self):
            self.tags = {}

        def save(self):
            pass

    fake = FakeMP4()
    monkeypatch.setattr(mutagen, "File", lambda *_a, **_kw: fake)

    audio = tmp_path / "Magnetic.m4a"
    audio.write_bytes(b"m4a")

    assert read_lyrics(audio) == ("", "")

    # Synced LRC writes sidecar .lrc AND embeds synced lyrics into the audio tag, bumping parent mtime
    import os
    os.utime(tmp_path, (1_000_000_000, 1_000_000_000))
    saved_text, source = save_lyrics(audio, "[00:00.57] Baby\n[00:02.14] Magnetic")
    assert source == "lrc"
    assert "[00:00.57] Baby" in saved_text
    assert audio.with_suffix(".lrc").is_file()
    assert fake.tags["\xa9lyr"] == ["[00:00.57] Baby\n[00:02.14] Magnetic\n"]
    assert read_lyrics(audio) == (saved_text, "lrc")
    assert tmp_path.stat().st_mtime > 1_000_000_000

    # Plain lyrics removes .lrc and embeds directly
    saved_plain, source_plain = save_lyrics(audio, "Just plain lyrics")
    assert source_plain == "embedded"
    assert not audio.with_suffix(".lrc").exists()
    assert fake.tags["\xa9lyr"] == ["Just plain lyrics\n"]
    assert read_lyrics(audio) == (saved_plain, "embedded")

    # Clearing removes both
    assert save_lyrics(audio, "   ") == ("", "")
    assert "\xa9lyr" not in fake.tags
    assert read_lyrics(audio) == ("", "")


