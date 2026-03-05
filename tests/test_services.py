from app.classification import classify_ad_type, classify_creative_format, classify_theme


def test_classify_ad_type_video():
    assert classify_ad_type({'asset': 'video'}) == 'video'


def test_classify_theme_offer():
    assert classify_theme('limited time 20% off') == 'offer/discount'


def test_classify_creative_doctor():
    assert classify_creative_format({}, 'Dermatologist recommended formula') == 'doctor-backed authority'
