from unittest.mock import create_autospec, patch

import pytest
import requests

from ru.hse.IAccountDataSource import IAccountDataSource
from ru.hse.IAuthorizationSource import IAuthorizationSource
from ru.hse.OperationResponse import OperationResponse
from ru.hse.client.AccountManager import AccountManager
from ru.hse.client.ApiClient import ApiClient


@pytest.mark.parametrize("body", [None, "x|y", 0, -42, 12.5, True])
def test_response_roundtrip(body):
    response = OperationResponse(0, body)
    restored = OperationResponse.from_string(response.to_result_string())
    assert restored.code == 0
    assert restored.body == body
    assert type(restored.body) is type(body)


def test_nested_response():
    response = OperationResponse(4, OperationResponse(5, "details"))
    restored = OperationResponse.from_string(response.to_result_string())
    assert restored.body.code == 5
    assert restored.body.body == "details"
    assert str(restored) == "INCORRECT RESPONCE[UNDEFINED ERROR[details]]"


def test_invalid_response():
    response = OperationResponse.from_string("0|2|invalid!")
    assert response.code == OperationResponse.UNDEFINED_ERROR


def test_zero_session():
    auth = create_autospec(IAuthorizationSource)
    data = create_autospec(IAccountDataSource)
    auth.register.return_value = OperationResponse(0, 0)
    auth.logout.return_value = OperationResponse(0)
    manager = AccountManager(auth, data)
    account = manager.register("user", "secret")
    assert account is not None
    assert account.active_session == 0
    assert manager.logout(account)
    auth.logout.assert_called_once_with("user", 0)


def test_timeout_and_tls():
    with patch("requests.post", side_effect=requests.Timeout) as post:
        response = ApiClient("https://example.invalid").deposit("user", 0, 1.0)
    assert response.code == OperationResponse.CONNECTION_ERROR
    assert post.call_args.kwargs["timeout"] == 10
    assert post.call_args.kwargs.get("verify", True) is True
