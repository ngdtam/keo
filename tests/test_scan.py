from keo.audio_info import AudioView
from keo.scan import ScanResult, scan


def test_scan_missing_dir_returns_zero(library, tmp_path):
    assert scan(tmp_path / "nope", library) == ScanResult(0, 0, 0)


def test_scan_imports_manual_file_and_skips_unchanged_mtime(library, tmp_path):
    music = tmp_path / "music"
    music.mkdir()
    track = music / "Sơn Tùng M-TP - Lạc Trôi.mp3"
    track.write_bytes(b"audio")

    calls = []

    def fake_loader(path):
        calls.append(path)
        return AudioView("MP3 · 320 kbps", (("Format", "MP3"),))

    first = scan(music, library, audio_loader=fake_loader, cover_checker=lambda p: True)
    assert first == ScanResult(added=1, updated=0, missing=0)
    assert len(calls) == 1
    songs = library.list_songs()
    assert len(songs) == 1
    assert songs[0].artist == "Sơn Tùng M-TP"
    assert songs[0].title == "Lạc Trôi"
    assert songs[0].audio_card == "MP3 · 320 kbps"
    assert songs[0].has_cover is True

    second = scan(music, library, audio_loader=fake_loader, cover_checker=lambda p: True)
    assert second == ScanResult(added=0, updated=0, missing=0)
    assert len(calls) == 1


def test_scan_clears_deleted_files_and_handles_corrupt_tags(library, tmp_path):
    music = tmp_path / "music"
    music.mkdir()
    track = music / "Artist - BadFile.opus"
    track.write_bytes(b"not-valid-audio")

    res = scan(music, library, audio_loader=lambda p: None, cover_checker=lambda p: False)
    assert res == ScanResult(added=1, updated=0, missing=0)

    track.unlink()
    res2 = scan(music, library, audio_loader=lambda p: None, cover_checker=lambda p: False)
    assert res2 == ScanResult(added=0, updated=0, missing=1)
    assert library.list_songs()[0].audio_path is None


def test_scan_skips_clear_when_mount_empty_for_tracked_library(library, tmp_path):
    music = tmp_path / "music"
    music.mkdir()
    for i in range(5):
        (music / f"Artist {i} - Song {i}.mp3").write_bytes(b"audio")
    res = scan(music, library, audio_loader=lambda p: None, cover_checker=lambda p: False)
    assert res == ScanResult(added=5, updated=0, missing=0)

    # Simulate an unmounted NAS share (empty directory)
    for f in music.iterdir():
        f.unlink()
    res2 = scan(music, library, audio_loader=lambda p: None, cover_checker=lambda p: False)
    assert res2 == ScanResult(added=0, updated=0, missing=0)
    assert all(s.audio_path is not None for s in library.list_songs())


def test_list_audio_finds_nested_artist_folders_and_skips_recycle(tmp_path):
    from keo.library import list_audio

    music = tmp_path / "music"
    (music / "Low G").mkdir(parents=True)
    (music / ".recycle").mkdir(parents=True)
    nested = music / "Low G" / "An Thần.mp3"
    nested.write_bytes(b"audio")
    trashed = music / ".recycle" / "Old.mp3"
    trashed.write_bytes(b"old")

    found = list_audio(music)
    assert nested in found
    assert trashed not in found


def test_organize_library_renames_audio_and_lrc_sidecar(library, tmp_path):
    from keo.scan import organize_library

    music = tmp_path / "music"
    music.mkdir()
    audio = music / "Low G - An Thần.mp3"
    audio.write_bytes(b"audio")
    lrc = music / "Low G - An Thần.lrc"
    lrc.write_text("[00:01.00] hi", encoding="utf-8")

    scan(music, library, audio_loader=lambda p: None, cover_checker=lambda p: False)
    moved = organize_library(music, library, "{artist}/{title}.{output-ext}")
    assert moved == 1

    target = music / "Low G" / "An Thần.mp3"
    assert target.is_file()
    assert target.with_suffix(".lrc").is_file()
    assert not audio.exists()
    assert not lrc.exists()
    assert library.list_songs()[0].audio_path == str(target)


def test_read_tags_and_organize_preserve_multiple_artists(library, tmp_path, monkeypatch):
    import types
    import mutagen
    from keo.scan import organize_library, read_tags

    music = tmp_path / "music"
    music.mkdir()
    audio = music / "Artist A, Artist B - Collab.mp3"
    audio.write_bytes(b"audio")

    fake_audio = types.SimpleNamespace(
        tags={"artist": ["Artist A", "Artist B"], "title": ["Collab"]}
    )
    monkeypatch.setattr(mutagen, "File", lambda *a, **kw: fake_audio)

    assert read_tags(audio) == ("Artist A, Artist B", "Collab")
    scan(music, library, audio_loader=lambda p: None, cover_checker=lambda p: False)
    assert library.list_songs()[0].artist == "Artist A, Artist B"
    assert organize_library(music, library, "{artists} - {title}.{output-ext}") == 0
    assert audio.is_file()


def test_plan_organize_prefers_embedded_tags_over_stale_db_artist(library, tmp_path, monkeypatch):
    import types
    import mutagen
    from keo.scan import plan_organize

    music = tmp_path / "music"
    music.mkdir()
    audio = music / "Osad, Hà An Huy - Như Một Người Rưng.mp3"
    audio.write_bytes(b"audio")
    library.mark_owned("vid_osad", "OSAD", "Như Một Người Rưng", "sp_osad")
    library.set_audio_path("vid_osad", str(audio))

    fake_audio = types.SimpleNamespace(
        tags={"artist": ["Osad", "Hà An Huy"], "title": ["Như Một Người Rưng"]}
    )
    monkeypatch.setattr(mutagen, "File", lambda *a, **kw: fake_audio)

    assert plan_organize(music, library, "{artists} - {title}.{output-ext}") == []
    planned = plan_organize(music, library, "{artists}/{title}.{output-ext}")
    assert len(planned) == 1
    assert planned[0][2] == music / "Osad, Hà An Huy" / "Như Một Người Rưng.mp3"

    # When embedded tags are absent, fall back to DB artist/title rather than filename stem.
    untagged = music / "wrong name - track.mp3"
    untagged.write_bytes(b"audio")
    library.mark_owned("vid_db", "Good Artist", "Good Title", "sp_db")
    library.set_audio_path("vid_db", str(untagged))
    monkeypatch.setattr(mutagen, "File", lambda *a, **kw: None)
    planned_fallback = plan_organize(music, library, "{artists} - {title}.{output-ext}")
    assert any(dst == music / "Good Artist - Good Title.mp3" for _, _, dst in planned_fallback)


def test_scan_reads_and_backfills_album_tag(library, tmp_path, monkeypatch):
    import types
    import mutagen

    music = tmp_path / "music"
    music.mkdir()
    audio = music / "Low G - An Thần.mp3"
    audio.write_bytes(b"audio")

    # Initial scan without album tag
    monkeypatch.setattr(
        mutagen,
        "File",
        lambda *a, **kw: types.SimpleNamespace(tags={"artist": ["Low G"], "title": ["An Thần"]}),
    )
    scan(music, library, audio_loader=lambda p: None, cover_checker=lambda p: False)
    assert library.list_songs()[0].album is None

    # Re-scan with same mtime once album tag exists backfills album
    monkeypatch.setattr(
        mutagen,
        "File",
        lambda *a, **kw: types.SimpleNamespace(
            tags={"artist": ["Low G"], "title": ["An Thần"], "album": ["Tán Gái"]}
        ),
    )
    scan(music, library, audio_loader=lambda p: None, cover_checker=lambda p: False)
    assert library.list_songs()[0].album == "Tán Gái"


def test_refresh_and_scan_sync_spotify_song_metadata_from_embedded_tags(library, tmp_path, monkeypatch):
    import types
    import mutagen
    from keo.scan import refresh_song_cache

    music = tmp_path / "music"
    music.mkdir()
    audio = music / "Osad, Hà An Huy - Như Một Người Rưng.mp3"
    audio.write_bytes(b"audio")
    library.mark_owned("vid_osad", "OSAD", "Như Một Người Rưng (feat. Hà An Huy)", "sp_osad")
    library.set_audio_path("vid_osad", str(audio))

    monkeypatch.setattr(
        mutagen,
        "File",
        lambda *a, **kw: types.SimpleNamespace(
            tags={
                "artist": ["Osad", "Hà An Huy"],
                "title": ["Như Một Người Rưng"],
                "album": ["Single"],
            }
        ),
    )
    refresh_song_cache(library, "spotify", "sp_osad", audio, audio_loader=lambda p: None, cover_checker=lambda p: False)
    updated = library.get_song_by_identifier("spotify", "sp_osad")
    assert updated.artist == "Osad, Hà An Huy"
    assert updated.title == "Như Một Người Rưng"
    assert updated.album == "Single"


def test_refresh_song_cache_preserves_artist_and_title_for_release_group_song(library, tmp_path, monkeypatch):
    import types
    import mutagen
    from keo.scan import refresh_song_cache

    music = tmp_path / "music"
    music.mkdir()
    audio = music / "SOOBIN - Heyyy.m4a"
    audio.write_bytes(b"audio")
    rg_song = library.add_to_library(
        "SOOBIN",
        "Heyyy",
        album="BẬT NÓ LÊN",
        album_type="album",
        deezer_album_id="847776962",
        video_id="dz:3630989632",
        track_number=8,
        disc_number=1,
    )
    library.set_song_spotify_id(rg_song.id, "sp_heyyy")
    library.set_audio_path("sp_heyyy", str(audio))

    monkeypatch.setattr(
        mutagen,
        "File",
        lambda *a, **kw: types.SimpleNamespace(
            tags={
                "artist": ["SOOBIN Hoàng Sơn"],
                "title": ["Heyyy (Single Version)"],
                "album": ["Heyyy"],
                "albumartist": ["Other"],
                "tracknumber": ["1/1"],
            }
        ),
    )
    refresh_song_cache(library, "spotify", "sp_heyyy", audio, audio_loader=lambda p: None, cover_checker=lambda p: False)
    updated = library.get_song(rg_song.id)
    assert updated is not None
    assert updated.artist == "SOOBIN"
    assert updated.title == "Heyyy"
    assert updated.album == "BẬT NÓ LÊN"
    assert updated.track_number == 8


def test_scan_ignores_woas_spotify_id_tag_while_reading_cover(library, tmp_path, monkeypatch):
    import types
    import mutagen

    music = tmp_path / "music"
    music.mkdir()
    audio = music / "Artist - Track.mp3"
    audio.write_bytes(b"audio")

    def fake_file(path, easy=False):
        if easy:
            return types.SimpleNamespace(tags={"artist": ["Artist"], "title": ["Track"]})
        return types.SimpleNamespace(
            tags={"WOAS": types.SimpleNamespace(url="https://open.spotify.com/track/4uLU6hMCjMI75M1A2tKUQC")}
        )

    monkeypatch.setattr(mutagen, "File", fake_file)
    scan(music, library, audio_loader=lambda p: None, cover_checker=lambda p: False)
    song = library.list_songs()[0]
    assert song.spotify_id is None


def test_scan_extracts_album_artist_track_and_disc_numbers(library, tmp_path, monkeypatch):
    import types
    import mutagen

    music = tmp_path / "music"
    music.mkdir()
    audio = music / "Feat Track.mp3"
    audio.write_bytes(b"audio")

    opens = []

    def fake_file(path, easy=False):
        opens.append(easy)
        if easy:
            return types.SimpleNamespace(
                tags={
                    "artist": ["Main Artist, Guest"],
                    "albumartist": ["Main Artist"],
                    "title": ["Track Four"],
                    "album": ["Big Album"],
                    "tracknumber": ["4/12"],
                    "discnumber": ["2/2"],
                }
            )
        return types.SimpleNamespace(tags={})

    monkeypatch.setattr(mutagen, "File", fake_file)
    scan(music, library, audio_loader=lambda p: None, cover_checker=lambda p: False)
    song = library.list_songs()[0]
    assert song.album == "Big Album"
    assert song.album_artist == "Main Artist"
    assert song.track_number == 4
    assert song.disc_number == 2
    assert opens.count(True) == 1


def test_plan_and_organize_use_album_track_tags_and_db_fallbacks(library, tmp_path, monkeypatch):
    import types
    import mutagen
    from keo.scan import organize_library, plan_organize

    music = tmp_path / "music"
    music.mkdir()
    tagged = music / "Artist - Track.m4a"
    tagged.write_bytes(b"audio")
    tagged.with_suffix(".lrc").write_text("[00:01.00] hi", encoding="utf-8")
    library.mark_owned("vid_tagged", "Stale Artist", "Track", "sp1")
    library.set_audio_path("vid_tagged", str(tagged))

    untagged = music / "Solo - Loose.m4a"
    untagged.write_bytes(b"audio")
    library.add_to_library(
        "Solo", "Loose", album=None, video_id="vid_loose", track_number=None,
    )
    library.mark_owned("vid_loose", "Solo", "Loose", None)
    library.set_audio_path("vid_loose", str(untagged))

    def fake_file(path, easy=False):
        if path == tagged and easy:
            return types.SimpleNamespace(
                tags={
                    "artist": ["Main, Guest"],
                    "albumartist": ["Main"],
                    "title": ["Track"],
                    "album": ["Debut LP"],
                    "tracknumber": ["2/10"],
                }
            )
        return None

    monkeypatch.setattr(mutagen, "File", fake_file)
    tpl = "{album-artist}/{album}/{track-number} - {title}.{output-ext}"
    planned = plan_organize(music, library, tpl)
    targets = {src: dst for _, src, dst in planned}
    assert targets[tagged] == music / "Main" / "Debut LP" / "02 - Track.m4a"
    assert targets[untagged] == music / "Solo" / "Singles" / "Loose.m4a"

    assert organize_library(music, library, tpl) == 2
    assert (music / "Main" / "Debut LP" / "02 - Track.m4a").is_file()
    assert (music / "Main" / "Debut LP" / "02 - Track.lrc").is_file()
    assert (music / "Solo" / "Singles" / "Loose.m4a").is_file()


def test_read_easy_tags_extracts_year_and_genre(tmp_path, monkeypatch):
    import types
    import mutagen
    from keo.scan import _read_easy_tags

    monkeypatch.setattr(
        mutagen,
        "File",
        lambda *a, **kw: types.SimpleNamespace(
            tags={
                "artist": ["SOOBIN"],
                "title": ["Heyyy"],
                "date": ["2024-06-25"],
                "genre": ["Pop"],
            }
        ),
    )
    easy = _read_easy_tags(tmp_path / "song.m4a")
    assert easy.year == "2024"
    assert easy.genre == "Pop"







