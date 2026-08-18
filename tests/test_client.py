import base64
import json
import urllib.error
import pytest

from io import BytesIO
from unittest.mock import MagicMock, patch
from email.message import Message
from umc_sdk.client import BitUmcClient
from umc_sdk.exceptions import UmcSdkHttpError, UmcSdkConnectionError
from umc_sdk.models import Employee


def test_request_dictionary_data_sends_expected_request() -> None:
    client = BitUmcClient(
        base_url="https://example.com/",
        api_key="test-api-key",
        login="test-login",
        password="test-password",
        timeout=15,
    )

    response_data = {
        "Ответ": {
            "Сотрудник": []
        }
    }

    response = MagicMock()
    response.read.return_value = json.dumps(
        response_data
    ).encode("utf-8")

    context_manager = MagicMock()
    context_manager.__enter__.return_value = response

    with patch(
        "umc_sdk.client.urllib.request.urlopen",
        return_value=context_manager,
    ) as urlopen_mock:
        result = client._request_dictionary_data(
            method="GetListEmployees",
        )

    request = urlopen_mock.call_args.args[0]

    expected_credentials = base64.b64encode(
        b"test-login:test-password"
    ).decode("ascii")

    assert result == response_data

    assert urlopen_mock.call_count == 1
    assert urlopen_mock.call_args.kwargs["timeout"] == 15

    assert request.full_url == "https://example.com/DictionaryData"
    assert request.get_method() == "POST"

    request_body = json.loads(
        request.data.decode("utf-8")
    )

    assert request_body == {
        "Key": "test-api-key",
        "Method": "GetListEmployees",
    }

    assert request.get_header("Content-type") == "application/json"
    assert request.get_header("Authorization") == (
        f"Basic {expected_credentials}"
    )

def test_get_employees_returns_normalized_employees() -> None:
    client = BitUmcClient(
        base_url="https://example.com",
        api_key="key",
        login="login",
        password="password",
    )

    uid = "employee-1"
    full_name = "Тест Тестов"
    first_name = "Тест"
    last_name = "Тестов"
    second_name = ""
    specialty_name = "Офтальмолог"
    specialty_uid = ""
    clinic_uid = "clinic-1"

    response_data = {
        "Ответ": {
            "Сотрудник": {
                "UID": uid,
                "Наименование": full_name,
                "Имя": first_name,
                "Фамилия": last_name,
                "Отчество": second_name,
                "Специализация": specialty_name,
                "Организация": clinic_uid,
            }
        }
    }

    with patch.object(
        client,
        "_request_dictionary_data",
        return_value=response_data,
    ) as request_mock:
        result = client.get_employees()

    assert result == [
        Employee(
            uid=uid,
            full_name=full_name,
            first_name=first_name,
            last_name=last_name,
            specialty_name=specialty_name,
            specialty_uid=specialty_uid,
            clinic_uid=clinic_uid,
        )
    ]

    request_mock.assert_called_once_with(
        method="GetListEmployees"
    )

def test_get_employees_returns_multiple_employees() -> None:
    client = BitUmcClient(
        base_url="https://example.com",
        api_key="key",
        login="login",
        password="password",
    )

    response_data = {
        "Ответ": {
            "Сотрудник": [
                {"UID": "employee-1"},
                {"UID": "employee-2"},
            ]
        }
    }

    with patch.object(
        client,
        "_request_dictionary_data",
        return_value=response_data,
    ):
        result = client.get_employees()

    assert len(result) == 2
    for employee in result:
        assert isinstance(employee, Employee)
    assert result[0].uid == "employee-1"
    assert result[1].uid == "employee-2"

def test_request_dictionary_data_converts_http_error() -> None:
    client = BitUmcClient(
        base_url="https://example.com",
        api_key="key",
        login="login",
        password="password",
    )

    original_error = urllib.error.HTTPError(
        url="https://example.com/DictionaryData",
        code=401,
        msg="Unauthorized",
        hdrs=Message(),
        fp=BytesIO(b'{"error": "Unauthorized"}'),
    )

    with patch(
        "umc_sdk.client.urllib.request.urlopen",
        side_effect=original_error,
    ):
        with pytest.raises(UmcSdkHttpError) as exc_info:
            client._request_dictionary_data(
                method="GetListEmployees",
            )

    error = exc_info.value

    assert error.status_code == 401
    assert error.reason == "Unauthorized"
    assert error.response_body == '{"error": "Unauthorized"}'
    assert error.__cause__ is original_error

def test_request_dictionary_data_converts_connection_error() -> None:
    client = BitUmcClient(
        base_url="https://example.com",
        api_key="key",
        login="login",
        password="password",
    )

    original_error = urllib.error.URLError(
        "Connection refused"
    )

    with patch(
        "umc_sdk.client.urllib.request.urlopen",
        side_effect=original_error,
    ):
        with pytest.raises(UmcSdkConnectionError) as exc_info:
            client._request_dictionary_data(
                method="GetListEmployees",
            )

    assert "Connection refused" in str(exc_info.value)
    assert exc_info.value.__cause__ is original_error