"""StoresListRequest accepts both published spellings of an equivalent filter."""

from iikocloud_client.models.filter_condition import FilterCondition
from iikocloud_client.models.filter_condition_v1 import FilterConditionV1
from iikocloud_client.models.stores_list_request import StoresListRequest


def test_original_and_versioned_filter_classes_have_the_same_wire_form() -> None:
    payload = {"field": "name", "op": "eq", "value": "Example", "extra": "kept"}
    for cls in (FilterCondition, FilterConditionV1):
        item = cls.from_dict(payload)
        request = StoresListRequest(filters=[item])
        assert request.to_dict()["filters"] == [payload]
        assert item.to_dict() == payload
