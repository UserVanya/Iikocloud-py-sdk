# OrderItemProduct


## Properties

Name | Type | Description | Notes
------------ | ------------- | ------------- | -------------
**bar_codes** | [**List[Barcode]**](Barcode.md) | Barcodes | [optional] 
**base_unit** | **str** | Base unit | [optional] 
**base_unit_code** | **str** | Base unit code | [optional] 
**base_unit_guid** | **str** | Base unit GUID | [optional] 
**category** | **str** | Category | [optional] 
**deleted** | **bool** | Deleted | [optional] 
**description** | **str** | Description | [optional] 
**internal_product_id** | **str** | Internal product ID | [optional] 
**internal_sku** | **str** | Internal SKU | [optional] 
**name** | **str** | Product name | [optional] 
**product_type** | **str** | Product type | [optional] 

## Example

```python
from iikocloud_client.models.order_item_product import OrderItemProduct

# TODO update the JSON string below
json = "{}"
# create an instance of OrderItemProduct from a JSON string
order_item_product_instance = OrderItemProduct.from_json(json)
# print the JSON string representation of the object
print(OrderItemProduct.to_json())

# convert the object into a dict
order_item_product_dict = order_item_product_instance.to_dict()
# create an instance of OrderItemProduct from a dict
order_item_product_from_dict = OrderItemProduct.from_dict(order_item_product_dict)
```
[[Back to Model list]](../README.md#documentation-for-models) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to README]](../README.md)


