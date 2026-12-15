from app.logic import clamp, clean_url

def test_urls():
    assert clean_url("mapgenie.io/x") == "https://mapgenie.io/x"
    assert clean_url("https://evil-mapgenie.io") is None

def test_offscreen_window_is_pulled_back():
    assert clamp((3000, -50, 800, 600), (0, 0, 1920, 1080)) == (1120, 0, 800, 600)

def test_blocklist():
    from app.logic import is_blocked
    d = {"doubleclick.net"}
    assert is_blocked("ad.x.doubleclick.net", d)
    assert not is_blocked("mapgenie.io", d)
