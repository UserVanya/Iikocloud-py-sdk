# OrderProductsAddRequest


## Properties

Name | Type | Description | Notes
------------ | ------------- | ------------- | -------------
**order_id** | **int** | Order ID | [optional] 
**product_ids** | **List[str]** | Array of product identifiers | [optional] 

## Example

```python
from iikocloud_client.models.order_products_add_request import OrderProductsAddRequest

# TODO update the JSON string below
json = "{}"
# create an instance of OrderProductsAddRequest from a JSON string
order_products_add_request_instance = OrderProductsAddRequest.from_json(json)
# print the JSON string representation of the object
print(OrderProductsAddRequest.to_json())

# convert the object into a dict
order_products_add_request_dict = order_products_add_request_instance.to_dict()
# create an instance of OrderProductsAddRequest from a dict
order_products_add_request_from_dict = OrderProductsAddRequest.from_dict(order_products_add_request_dict)
```
[[Back to Model list]](../README.md#documentation-for-models) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to README]](../README.md)


