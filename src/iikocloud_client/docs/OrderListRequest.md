# OrderListRequest


## Properties

Name | Type | Description | Notes
------------ | ------------- | ------------- | -------------
**filters** | [**OrderListFilters**](OrderListFilters.md) | Filter for the order list | [optional] 
**limit** | **int** | Number of items | [optional] 
**offset** | **int** | Offset in the request (for pagination) | [optional] 
**store** | **int** | Store ID | [optional] 

## Example

```python
from iikocloud_client.models.order_list_request import OrderListRequest

# TODO update the JSON string below
json = "{}"
# create an instance of OrderListRequest from a JSON string
order_list_request_instance = OrderListRequest.from_json(json)
# print the JSON string representation of the object
print(OrderListRequest.to_json())

# convert the object into a dict
order_list_request_dict = order_list_request_instance.to_dict()
# create an instance of OrderListRequest from a dict
order_list_request_from_dict = OrderListRequest.from_dict(order_list_request_dict)
```
[[Back to Model list]](../README.md#documentation-for-models) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to README]](../README.md)


