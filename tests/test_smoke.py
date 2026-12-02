def test_imports():
    import evennia
    import PySide6
    import httpx

    assert evennia.__version__
    assert PySide6.__version__
    assert httpx.__version__