from dataclasses import dataclass, field


@dataclass(kw_only=True)
class Clinic:
    uid: str
    name: str

@dataclass(kw_only=True)
class Employee:
    uid: str
    full_name: str
    first_name: str
    last_name: str
    specialty_name: str
    specialty_uid: str
    services: list[EmployeeService] = field(
        default_factory=list
    )
    clinic_uid: str
    duration: str = ''
    second_name: str = ''
    photo: str = ''
    description: str = ''
    rating: str = ''

@dataclass(kw_only=True)
class Service:
    uid: str
    name: str
    type_of_item: str
    art_number: str | None
    price: int | float
    duration: str
    measure_unit: str
    parent_uid: str
    isFolder: bool

@dataclass(kw_only=True)
class EmployeeService:
    uid: str
    duration: str