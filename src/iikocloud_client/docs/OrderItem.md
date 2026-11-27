# OrderItem


## Properties

Name | Type | Description | Notes
------------ | ------------- | ------------- | -------------
**confirmed_amt** | **float** | Confirmed amount for the item | [optional] 
**confirmed_qty** | **float** | Confirmed quantity for the item | [optional] 
**line_id** | **int** | Line ID | [optional] 
**max_qty** | **float** | Maximum quantity (base unit) | [optional] 
**min_qty** | **float** | Minimum quantity (base unit) | [optional] 
**ordered_amt** | **float** | Order amount for the item | [optional] 
**ordered_qty** | **float** | Quantity ordered | [optional] 
**product** | [**OrderItemProduct**](OrderItemProduct.md) | Product object for the order item | [optional] 
**suggested_qty** | **float** | Suggested quantity for ordering | [optional] 
**units** | [**List[ItemUnit]**](ItemUnit.md) | Array of measurement units for the item | [optional] 
**warnings** | [**List[ItemWarning]**](ItemWarning.md) | Warnings | [optional] 

## Example

```python
from iikocloud_client.models.order_item import OrderItem

# TODO update the JSON string below
json = "{}"
# create an instance of OrderItem from a JSON string
order_item_instance = OrderItem.from_json(json)
# print the JSON string representation of the object
print(OrderItem.to_json())

# convert the object into a dict
order_item_dict = order_item_instance.to_dict()
# create an instance of OrderItem from a dict
order_item_from_dict = OrderItem.from_dict(order_item_dict)
```
[[Back to Model list]](../README.md#documentation-for-models) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to README]](../README.md)


