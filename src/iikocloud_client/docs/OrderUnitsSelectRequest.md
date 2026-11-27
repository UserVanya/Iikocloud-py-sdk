# OrderUnitsSelectRequest


## Properties

Name | Type | Description | Notes
------------ | ------------- | ------------- | -------------
**order_id** | **int** | Order ID | [optional] 
**units** | [**List[OrderUnitsSelectUnit]**](OrderUnitsSelectUnit.md) | Array of units with quantities | [optional] 

## Example

```python
from iikocloud_client.models.order_units_select_request import OrderUnitsSelectRequest

# TODO update the JSON string below
json = "{}"
# create an instance of OrderUnitsSelectRequest from a JSON string
order_units_select_request_instance = OrderUnitsSelectRequest.from_json(json)
# print the JSON string representation of the object
print(OrderUnitsSelectRequest.to_json())

# convert the object into a dict
order_units_select_request_dict = order_units_select_request_instance.to_dict()
# create an instance of OrderUnitsSelectRequest from a dict
order_units_select_request_from_dict = OrderUnitsSelectRequest.from_dict(order_units_select_request_dict)
```
[[Back to Model list]](../README.md#documentation-for-models) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to README]](../README.md)


