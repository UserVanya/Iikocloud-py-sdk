# OrderSupplierSelectRequest


## Properties

Name | Type | Description | Notes
------------ | ------------- | ------------- | -------------
**order_id** | **int** | Order ID | [optional] 
**supplier_id** | **str** | Supplier identifier | [optional] 

## Example

```python
from iikocloud_client.models.order_supplier_select_request import OrderSupplierSelectRequest

# TODO update the JSON string below
json = "{}"
# create an instance of OrderSupplierSelectRequest from a JSON string
order_supplier_select_request_instance = OrderSupplierSelectRequest.from_json(json)
# print the JSON string representation of the object
print(OrderSupplierSelectRequest.to_json())

# convert the object into a dict
order_supplier_select_request_dict = order_supplier_select_request_instance.to_dict()
# create an instance of OrderSupplierSelectRequest from a dict
order_supplier_select_request_from_dict = OrderSupplierSelectRequest.from_dict(order_supplier_select_request_dict)
```
[[Back to Model list]](../README.md#documentation-for-models) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to README]](../README.md)


