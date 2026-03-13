"""Small deterministic examples for flow and path-oriented tools."""


def route_order(total: int, is_member: bool, wants_express: bool) -> str:
    """Route an order through a few distinct branches."""
    if total > 100:
        if wants_express:
            return "bulk-express"
        return "bulk-standard"

    if is_member:
        if wants_express:
            return "member-express"
        return "member-standard"

    if wants_express:
        return "guest-express"
    return "guest-standard"
