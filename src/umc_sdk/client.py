import json
import urllib.request
import urllib.error
import base64

from umc_sdk.mapper import map_employee, map_clinic, map_service
from umc_sdk.models import Employee, Clinic, Service
from umc_sdk.parser import parse_response_items
from umc_sdk.exceptions import UmcSdkHttpError, UmcSdkConnectionError


class BitUmcClient:
    def __init__(
            self,
            *,
            base_url: str,
            api_key: str,
            login: str,
            password: str,
            timeout: int = 15
    ) -> None:
        if api_key == "":
            raise ValueError("API key must not be empty")

        if login == "":
            raise ValueError("Login must not be empty")

        if password == "":
            raise ValueError("Password must not be empty")

        if base_url == "":
            raise ValueError("Base url must not be empty")

        self._base_url = base_url.rstrip("/")
        self._api_key = api_key
        self._login = login
        self._password = password
        self._timeout = timeout

    def _create_basic_auth_header(self) -> str:
        creds = f"{self._login}:{self._password}"
        encoded_bytes = base64.b64encode(creds.encode('utf-8'))
        encoded_creds = encoded_bytes.decode("ascii")

        return f"Basic {encoded_creds}"

    def _request_dictionary_data(self, method: str) -> dict:
        try:
            payload = {
                "Key": self._api_key,
                "Method": method,
            }

            request = urllib.request.Request(
                url=f"{self._base_url}/DictionaryData",
                data=json.dumps(payload).encode("utf-8"),
                headers={
                    "Content-Type": "application/json",
                    "Authorization": self._create_basic_auth_header(),
                },
                method="POST",
            )

            with urllib.request.urlopen(request, timeout=self._timeout) as response:
                response_body = response.read()

            return json.loads(response_body)

        except urllib.error.HTTPError as ex:
            error_body = ex.read().decode(
                "utf-8",
                errors="replace",
            )

            raise UmcSdkHttpError(
                status_code=ex.code,
                reason=str(ex.reason),
                response_body=error_body,
            ) from ex
        except urllib.error.URLError as exc:
            raise UmcSdkConnectionError(
                f"BitMedic connection error: {exc.reason}"
            ) from exc

    def get_clinics(self) -> list[Clinic]:
        items = parse_response_items(
            self._request_dictionary_data(method="GetListClinic"),
            'Клиника'
        )
        return [
            map_clinic(item)
            for item in items
        ]


    def get_employees(self) -> list[Employee]:
        items = parse_response_items(
            self._request_dictionary_data(method="GetListEmployees"),
            'Сотрудник'
        )
        return [
            map_employee(item)
            for item in items
        ]

    def get_services(self) -> list[Service]:
        items = parse_response_items(
            self._request_dictionary_data(method="GetNomenclatureAndPrices"),
            'Каталог'
        )
        return [
            map_service(item)
            for item in items
        ]

