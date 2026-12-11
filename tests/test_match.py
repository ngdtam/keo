import pytest

from keo.match import Name, clean_title, is_close, normalize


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
    assert clean_title("MỘNG YU - AMEE x MCK | Official Music Video (‘MỘNGMEE’ mini album)", "AMEE") == "MỘNG YU - AMEE x MCK"
    assert clean_title("Song (Official Audio) [MV]") == "Song"
    # Preserves edition markers and non-matching prefixes
    assert clean_title("Em Iu - (Kirimi Remix)", "Prod Kirimi") == "Em Iu - (Kirimi Remix)"
    assert clean_title("Song (Live)") == "Song (Live)"


def test_is_close_matches_mv_title_against_clean_spotify_title():
    heard = Name("MIN", "MIN x ĐEN VÂU - VÌ YÊU CỨ ĐÂM ĐẦU | OFFICIAL MUSIC VIDEO")
    candidate = Name("MIN, Đen, JustaTee", "Vì Yêu Cứ Đâm Đầu")
    assert is_close(heard, candidate)
