def parse_response_items(
    response: dict,
    item_key: str,
) -> list[dict]:
    root = response["Ответ"]
    items = root[item_key]

    return normalize_items(items)

def normalize_items(items: object) -> list[dict]:
    if isinstance(items, dict):
        items = [items]

    if isinstance(items, list):
        if not all(isinstance(item, dict) for item in items):
            raise ValueError(
                "All response items must be objects"
            )

        return items

    if items == "" or items is None:
        return []

    raise ValueError(
        f"Unexpected response items type: {type(items).__name__}"
    )

def parse_employee_services(employee: dict) -> list[dict]:
    main_services = employee.get("ОсновныеУслуги")

    if main_services == "" or main_services is None:
        return []

    if not isinstance(main_services, dict):
        raise ValueError(
            "Unexpected type of ОсновныеУслуги"
        )

    items = main_services.get("ОсновнаяУслуга")

    return normalize_items(items)