# ShortOrder


## Properties

Name | Type | Description | Notes
------------ | ------------- | ------------- | -------------
**id** | **int** | Order identifier | [optional] 
**order_number** | **str** | External order number | [optional] 
**order_status** | **str** | Current status of the order within the process | [optional] 
**workflow_id** | **int** | Identifier of the workflow process within which the order is processed | [optional] 
**workflow_stage** | **str** | Current workflow stage for the order | [optional] 

## Example

```python
from iikocloud_client.models.short_order import ShortOrder

# TODO update the JSON string below
json = "{}"
# create an instance of ShortOrder from a JSON string
short_order_instance = ShortOrder.from_json(json)
# print the JSON string representation of the object
print(ShortOrder.to_json())

# convert the object into a dict
short_order_dict = short_order_instance.to_dict()
# create an instance of ShortOrder from a dict
short_order_from_dict = ShortOrder.from_dict(short_order_dict)
```
[[Back to Model list]](../README.md#documentation-for-models) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to README]](../README.md)


