import pytest
from django.core.exceptions import ImproperlyConfigured

from tsosi.app_settings import app_settings
from tsosi.data import data_updates


def test_scipost_refresh_skipped_without_auth(settings, monkeypatch):
    del settings.TSOSI_SCIPOST_AUTH

    def fail():
        raise AssertionError("SciPost must not be called")

    monkeypatch.setattr(data_updates, "get_api_config", fail)
    assert app_settings.SCIPOST_AUTH is None
    data_updates.refresh_scipost_data()


def test_scipost_auth_still_validated(settings):
    settings.TSOSI_SCIPOST_AUTH = {"username": "TSOSI"}
    with pytest.raises(ImproperlyConfigured):
        app_settings.SCIPOST_AUTH
