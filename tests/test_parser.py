import json
import pytest

from umc_sdk.parser import normalize_items, parse_response_items, parse_employee_services
from pathlib import Path

FIXTURES_DIR = f"{Path(__file__).parent}/fixtures"

def test_normalize_items_wraps_dict_in_list() -> None:
    employee = {
        "UID": "123",
        "Наименование": "Иванов Тест",
    }

    result = normalize_items(employee)

    assert result == [employee]


def test_normalize_items_returns_list() -> None:
    employees = [
        {
            "UID": "1",
            "Наименование": "Иванов",
        },
        {
            "UID": "2",
            "Наименование": "Петров",
        },
    ]

    result = normalize_items(employees)

    assert result == employees
    assert result is employees

@pytest.mark.parametrize(
    "items",
    [
        "",
        None,
    ],
)
def test_normalize_items_converts_empty_values_to_empty_list(
    items: object,
) -> None:
    result = normalize_items(items)

    assert result == []

def test_normalize_items_raises_error_for_unexpected_type() -> None:
    with pytest.raises(ValueError):
        normalize_items(123)

def test_parse_response_items_normalizes_employees() -> None:
    with open(f'{FIXTURES_DIR}/GetEmployees.json', 'r', encoding='utf-8') as file:
        response = json.load(file)

        assert isinstance(response["Ответ"], dict)

        result = parse_response_items(
            response=response,
            item_key="Сотрудник",
        )
        assert len(result) > 1

        for employee in result:
            assert isinstance(employee["UID"], str) and len(employee["UID"]) == 36
            assert isinstance(employee["Наименование"], str) and len(employee["Наименование"]) > 3



def test_parse_response_items_normalizes_single_employee() -> None:
    with open(f'{FIXTURES_DIR}/GetSingleEmployee.json', 'r', encoding='utf-8') as file:
        response = json.load(file)

        assert isinstance(response["Ответ"], dict)

        result = parse_response_items(
            response=response,
            item_key="Сотрудник",
        )

        assert len(result) == 1
        assert isinstance(result[0]["UID"], str) and len(result[0]["UID"]) == 36

def test_parse_response_items_raises_error_without_response_root() -> None:
    response = {}

    with pytest.raises(KeyError):
        parse_response_items(
            response=response,
            item_key="Сотрудник",
        )

def test_parse_response_items_raises_error_without_item_key() -> None:
    response = {
        "Ответ": {}
    }

    with pytest.raises(KeyError):
        parse_response_items(
            response=response,
            item_key="Сотрудник",
        )

@pytest.mark.parametrize(
    "main_services",
    [
        "",
        None,
    ],
)
def test_parse_employee_services_returns_empty_list_for_empty_value(
    main_services: object,
) -> None:

    employee = {
        "ОсновныеУслуги": main_services,
    }

    result = parse_employee_services(employee)

    assert result == []

def test_parse_employee_services_normalizes_single_service() -> None:
    service = {
        "UID": "service-1",
        "Продолжительность": "0001-01-01T00:00:00",
    }
    employee = {
        "ОсновныеУслуги": {
            "ОсновнаяУслуга": service
        }
    }

    result = parse_employee_services(employee)

    assert result == [service]

def test_parse_employee_services_normalizes_multiple_service() -> None:
    with open(f'{FIXTURES_DIR}/GetSingleEmployee.json', 'r', encoding='utf-8') as file:
        response = json.load(file)

        assert isinstance(response["Ответ"], dict)

        employees = parse_response_items(
            response=response,
            item_key="Сотрудник",
        )
        result = parse_employee_services(employees[0])

        assert len(result) == 3
        assert isinstance(result[0]["UID"], str) and isinstance(result[1]["UID"], str) and isinstance(result[2]["UID"], str)
        assert len(result[0]["UID"]) == 36 and len(result[1]["UID"]) == 36 and len(result[2]["UID"]) == 36
        assert result[0]["UID"] != result[1]["UID"] != result[2]["UID"]

def test_parse_employee_services_raises_error_for_unexpected_type() -> None:
    employee = {
        "ОсновныеУслуги": 123,
    }

    with pytest.raises(ValueError):
        parse_employee_services(employee)

def test_normalize_items_rejects_non_dict_list_items() -> None:
    items = [
        {"UID": "1"},
        123,
    ]

    with pytest.raises(ValueError):
        normalize_items(items)