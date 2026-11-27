# OrderGetRequest


## Properties

Name | Type | Description | Notes
------------ | ------------- | ------------- | -------------
**id** | **int** | Order ID | [optional] 
**store** | **int** | Store ID | [optional] 

## Example

```python
from iikocloud_client.models.order_get_request import OrderGetRequest

# TODO update the JSON string below
json = "{}"
# create an instance of OrderGetRequest from a JSON string
order_get_request_instance = OrderGetRequest.from_json(json)
# print the JSON string representation of the object
print(OrderGetRequest.to_json())

# convert the object into a dict
order_get_request_dict = order_get_request_instance.to_dict()
# create an instance of OrderGetRequest from a dict
order_get_request_from_dict = OrderGetRequest.from_dict(order_get_request_dict)
```
[[Back to Model list]](../README.md#documentation-for-models) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to README]](../README.md)


