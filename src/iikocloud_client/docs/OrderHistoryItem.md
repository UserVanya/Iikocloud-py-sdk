# OrderHistoryItem


## Properties

Name | Type | Description | Notes
------------ | ------------- | ------------- | -------------
**approved_by** | **str** | Approved by | [optional] 
**var_date** | **str** | Change date | [optional] 
**new_stage** | **str** | New stage | [optional] 
**old_stage** | **str** | Previous stage | [optional] 

## Example

```python
from iikocloud_client.models.order_history_item import OrderHistoryItem

# TODO update the JSON string below
json = "{}"
# create an instance of OrderHistoryItem from a JSON string
order_history_item_instance = OrderHistoryItem.from_json(json)
# print the JSON string representation of the object
print(OrderHistoryItem.to_json())

# convert the object into a dict
order_history_item_dict = order_history_item_instance.to_dict()
# create an instance of OrderHistoryItem from a dict
order_history_item_from_dict = OrderHistoryItem.from_dict(order_history_item_dict)
```
[[Back to Model list]](../README.md#documentation-for-models) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to README]](../README.md)


