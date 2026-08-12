
from umc_sdk.client import BitUmcClient
from umc_sdk.config import api_key, base_url, api_login, api_password
from umc_sdk.exceptions import UmcSdkConnectionError, UmcSdkHttpError, UmcSdkError

try:
    client = BitUmcClient(
        base_url=base_url,
        api_key=api_key,
        login=api_login,
        password=api_password,
    )

    clinics = client.get_clinics()
    employees = client.get_employees()
    services = client.get_services()

    print(
        clinics,
        {
            employee['Специализация']
            for employee in employees
        },
        services.pop()
    )
except UmcSdkHttpError as ex:
    print(ex)
    print(ex.response_body)
except UmcSdkConnectionError as ex:
    print(ex)
except Exception as ex:
    raise UmcSdkError() from ex
else:
    print("success")
finally:
    print('final')