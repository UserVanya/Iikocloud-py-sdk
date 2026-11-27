# PurchasingCreateOrderRequest


## Properties

Name | Type | Description | Notes
------------ | ------------- | ------------- | -------------
**due_date** | **str** | Order due date (format: 2006-01-02 15:04) | [optional] 
**planned_delivery_date** | **str** | Planned delivery date (format: 2006-01-02 15:04) | [optional] 
**store_id** | **int** | Store ID | [optional] 
**workflow_id** | **int** | Workflow ID | [optional] 

## Example

```python
from iikocloud_client.models.purchasing_create_order_request import PurchasingCreateOrderRequest

# TODO update the JSON string below
json = "{}"
# create an instance of PurchasingCreateOrderRequest from a JSON string
purchasing_create_order_request_instance = PurchasingCreateOrderRequest.from_json(json)
# print the JSON string representation of the object
print(PurchasingCreateOrderRequest.to_json())

# convert the object into a dict
purchasing_create_order_request_dict = purchasing_create_order_request_instance.to_dict()
# create an instance of PurchasingCreateOrderRequest from a dict
purchasing_create_order_request_from_dict = PurchasingCreateOrderRequest.from_dict(purchasing_create_order_request_dict)
```
[[Back to Model list]](../README.md#documentation-for-models) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to README]](../README.md)


