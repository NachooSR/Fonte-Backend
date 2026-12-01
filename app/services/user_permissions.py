ALLOWED_ROLE_CREATIONS = {
    "owner": {"manager"},
    "manager": {"employee"},
    "employee": set(),
}


def can_create_role(actor_role: str, target_role: str) -> bool:
    allowed_targets = ALLOWED_ROLE_CREATIONS.get(actor_role.lower(), set())
    return target_role.lower() in allowed_targets


def manager_can_assign_store(
    requested_store_id: int | None,
    managed_store_ids: set[int],
) -> bool:
    return requested_store_id is not None and requested_store_id in managed_store_ids
