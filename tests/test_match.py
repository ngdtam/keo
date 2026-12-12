import pytest

from keo.match import Name, artists_overlap, clean_title, edition_flags, is_close, is_mv_title, normalize, title_variants


@pytest.mark.parametrize(
    ("raw", "expected"),
    [
        ("Lạc Trôi", "lạc trôi"),
        ("  Hello   World ", "hello world"),
        ("Don't Stop!", "dont stop"),
        ("Song (feat. Someone)", "song"),
        ("Song [ft. Someone]", "song"),
        ("Song feat. Someone Else", "song"),
        ("Song ft Someone", "song"),
        ("Sơn Tùng M-TP", "sơn tùng mtp"),
        ("ＡＢＣ", "abc"),
        ("Left Right", "left right"),
    ],
)
def test_normalize(raw, expected):
    assert normalize(raw) == expected


def test_same_title_and_artist_after_normalizing_is_close():
    heard = Name("Sơn Tùng M-TP", "Lạc Trôi")
    candidate = Name("SƠN TÙNG M-TP", "Lạc Trôi (feat. Triple D)")
    assert is_close(heard, candidate)


def test_artist_inside_a_longer_name_as_whole_words_is_close():
    assert is_close(Name("Jimin", "Like Crazy"), Name("Park Jimin", "Like Crazy"))
    assert is_close(Name("Park Jimin", "Like Crazy"), Name("Jimin", "Like Crazy"))


def test_part_of_a_word_is_not_close():
    assert not is_close(Name("min", "Like Crazy"), Name("Jimin", "Like Crazy"))


def test_different_title_is_not_close():
    assert not is_close(Name("Đen", "Bài Này Chill Phết"), Name("Đen", "Đưa Nhau Đi Trốn"))


def test_empty_artist_is_not_close():
    assert not is_close(Name("", "Lạc Trôi"), Name("Sơn Tùng M-TP", "Lạc Trôi"))


def test_clean_title_strips_mv_noise_and_artist_prefix():
    assert (
        clean_title("MIN x ĐEN VÂU - VÌ YÊU CỨ ĐÂM ĐẦU | OFFICIAL MUSIC VIDEO", "MIN")
        == "VÌ YÊU CỨ ĐÂM ĐẦU"
    )
    assert clean_title("MỘNG YU - AMEE x MCK | Official Music Video (‘MỘNGMEE’ mini album)", "AMEE") == "MỘNG YU"
    assert clean_title("RPT MCK - TẠI VÌ SAO | Official Music Video", "MCK // Nger") == "TẠI VÌ SAO"
    assert clean_title("WEAN – shhhhhhh.. feat tlinh (Official Lyrics Video)", "wean") == "shhhhhhh.. feat tlinh"
    assert clean_title("Song (Official Audio) [MV]") == "Song"
    assert is_mv_title("MỘNG YU - AMEE x MCK | Official Music Video (‘MỘNGMEE’ mini album)", "AMEE")
    assert not is_mv_title("Lạc Trôi", "Sơn Tùng M-TP")
    # Preserves edition markers and non-matching prefixes
    assert clean_title("Em Iu - (Kirimi Remix)", "Prod Kirimi") == "Em Iu - (Kirimi Remix)"
    assert clean_title("Song (Live)") == "Song (Live)"
    assert edition_flags("Wrong Times (Beat)") == ("beat",)
    assert edition_flags("BÙA YÊU - BÍCH PHƯƠNG (KAIXOLIT BOOTLEG)") == ("bootleg",)
    assert edition_flags("05 (Không Phai) ( phiên bản Phong Max )") == ("phiên bản",)


def test_is_close_matches_mv_title_against_clean_spotify_title():
    heard = Name("MIN", "MIN x ĐEN VÂU - VÌ YÊU CỨ ĐÂM ĐẦU | OFFICIAL MUSIC VIDEO")
    candidate = Name("MIN, Đen, JustaTee", "Vì Yêu Cứ Đâm Đầu")
    assert is_close(heard, candidate)
    assert "vi yeu cu dam dau" in title_variants(
        "MIN x ĐEN VÂU x JUSTATEE - VÌ YÊU CỨ ĐÂM ĐẦU (VYCĐĐ) | OFFICIAL MUSIC VIDEO",
        "MIN",
    )


def test_artists_overlap_handles_multi_artist_diacritics_aliases_and_stage_names():
    assert artists_overlap("TeuYungBoy, BIG WIND, DONAL", "TeuYungBoy")
    assert artists_overlap("Sơn Tùng M-TP", "Son Tung M-TP")
    assert artists_overlap("Wonder Girls (원더걸스)", "Wonder Girls")
    assert artists_overlap("(S)TRONG", "(S)TRONG")
    assert artists_overlap("SOOBIN", "Soobin Hoàng Sơn")

    assert not artists_overlap("RAP VIỆT", "RAP VIỆT REMIX")
    assert not artists_overlap("min", "Jimin")
    assert not artists_overlap("Artist A", "Artist B")


def test_title_variants_handles_bilingual_with_ost_and_vietnamese_tone_placement():
    assert "ddudu ddudu" in title_variants("뚜두뚜두(DDU-DU DDU-DU)")
    assert "love scenario" in title_variants("LOVE SCENARIO (사랑을 했다)")
    assert "gotta go" in title_variants("벌써 12시 Gotta Go")
    assert "kho bau" in title_variants("Kho Báu (with Rhymastic)")
    assert "ngay chua giong bao" in title_variants('Ngày Chưa Giông Bão (Theme Song From "Người Bất Tử")')
    assert title_variants("ĐOÁ HOA") & title_variants("ĐÓA HOA")

    # Keeps "(Playing With Fire)" intact and never strips edition markers via bilingual extraction
    assert "playing with fire" in title_variants("불장난(Playing With Fire)")
    assert "doa hoa" not in title_variants("ĐOÁ HOA (Remix)")
    assert "live" not in title_variants("가나다 (Live)")
    assert "remix" not in title_variants("가나다 (Remix)")
