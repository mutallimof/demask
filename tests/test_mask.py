from demask import mask


def test_mask_returns_text_unchanged():
    assert mask("hello") == "hello"
    