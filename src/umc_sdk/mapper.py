from umc_sdk.models import Employee, EmployeeService, Clinic, Service
from umc_sdk.parser import parse_employee_services

def map_clinic(data: dict[str, object]) -> Clinic:
    return Clinic(
        uid=_get_string(data, "UID"),
        name=_get_string(data, 'Наименование')
    )


def map_employee(data: dict[str, object]) -> Employee:
    uid = data["UID"]
    if not isinstance(uid, str):
        raise ValueError("Employee UID must be str")

    specialty_name = _get_string(data, "Специализация")
    if len(specialty_name) <= 0:
        specialty_name = 'Без основной специализации'

    service_items = parse_employee_services(data)
    main_services = [
        map_employee_service(service)
        for service in service_items
    ]

    return Employee(
        uid=_get_string(data, "UID"),
        full_name=_get_string(data, 'Наименование'),
        last_name=_get_string(data, 'Фамилия'),
        first_name=_get_string(data, 'Имя'),
        second_name=_get_string(data, 'Отчество'),
        specialty_name=specialty_name,
        clinic_uid=_get_string(data, 'Организация'),
        specialty_uid='',
        description=_get_string(data, 'КраткоеОписание'),
        photo=_get_string(data, 'Фото'),
        rating=_get_string(data, 'СреднийРейтинг'),
        services=main_services,
    )

def map_employee_service(
    data: dict[str, object],
) -> EmployeeService:
    return EmployeeService(
        uid=_get_string(data, "UID"),
        duration=_get_string(data, "Продолжительность"),
    )

def map_service(data: dict[str, object]) -> Service:
    return Service(
        uid=_get_string(data, "UID"),
        name = _get_string(data, 'Наименование'),
        type_of_item = _get_string(data, 'Вид'),
        art_number = _get_string(data, 'Артикул'),
        price = _get_float(data, 'Цена'),
        duration = _get_string(data, 'Продолжительность'),
        measure_unit = _get_string(data, 'БазоваяЕдиницаИзмерения'),
        parent_uid = _get_string(data, 'Родитель'),
        isFolder=_is_truthy(data.get('ЭтоПапка')),
    )

def _get_string(
    data: dict[str, object],
    key: str,
) -> str:
    return _to_string(data.get(key))


def _is_truthy(value: object) -> bool:
    return _to_string(value) in {'true', '1', 'True', 'TRUE'}


def _to_string(value: object) -> str:
    if value is None:
        return ''

    if isinstance(value, bool):
        if value:
            return '1'

        if not value:
            return ''

    if isinstance(value, (str, int, float)):
        try:
            return str(value)
        except ValueError as error:
            raise ValueError(f"Unexpected typ of value: {type(value)}") from error

    return ''

def _get_float(data: dict[str, object], key: str) -> float:
    value = data.get(key)

    if value is None:
        return 0.0

    if isinstance(value, str):
        value = value.strip()
        if not value:
            return 0.0

    if isinstance(value, (str, int, float)) and not isinstance(value, bool):
        try:
            return float(value)
        except ValueError as error:
            raise ValueError(f"{key} must be a number") from error

    raise ValueError(f"{key} must be a number, got {type(value).__name__}")
