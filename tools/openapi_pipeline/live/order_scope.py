"""Use the demo for orders, procurement orders and reservations in maintainer live tests."""


def demo_order_path(path: str) -> bool:
    parts = path.strip("/").split("/")
    if len(parts) < 3 or parts[0] != "api":
        return False
    if parts[1:4] == ["purchasing", "v1", "orders"]:
        return True
    if parts[2] == "deliveries":
        # The order-type dictionary contains service configuration.
        return parts[3:] != ["order_types"]
    return parts[2] in {"order", "reserve"}
