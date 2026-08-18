import pytest

from umc_sdk.mapper import map_employee
from umc_sdk.models import Employee


def test_map_employee() -> None:
    data = {
        "UID": "employee-1",
        "Наименование": "Иванов Иван Иванович",
        "Фамилия": "Иванов",
        "Имя": "Иван",
        "Отчество": "Иванович",
        "Специализация": "Офтальмология",
        "Организация": "clinic-1",
        "ОсновныеУслуги": "",
        "КраткоеОписание": "",
        "Фото": "",
        "СреднийРейтинг": "",
    }

    result = map_employee(data)

    expected = Employee(
        uid="employee-1",
        full_name="Иванов Иван Иванович",
        last_name="Иванов",
        first_name="Иван",
        second_name="Иванович",
        specialty_name="Офтальмология",
        specialty_uid="",
        clinic_uid="clinic-1",
    )

    assert result == expected

def test_map_employee_raises_error_for_invalid_uid() -> None:
    data = {
        "UID": None,
        "Наименование": "Иванов Иван",
        "Фамилия": "Иванов",
        "Имя": "Иван",
        "Отчество": "",
        "Специализация": "",
        "Организация": "clinic-1",
        "ОсновныеУслуги": "",
    }

    with pytest.raises(
            ValueError,
            match=r"UID must be str",
    ):
        map_employee(data)