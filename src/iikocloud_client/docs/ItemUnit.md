# ItemUnit


## Properties

Name | Type | Description | Notes
------------ | ------------- | ------------- | -------------
**is_quantity_confirmed** | **bool** | Quantity confirmed | [optional] 
**packing_unit** | **str** | Packing unit | [optional] 
**price** | **float** | Price | [optional] 
**price_vat_exclusive** | **float** | Price (VAT excl.) | [optional] 
**quantity_confirmed** | **float** | Confirmed quantity | [optional] 
**quantity_ordered** | **float** | Ordered quantity | [optional] 
**supplier_product_id** | **str** | Supplier product ID | [optional] 
**supplier_product_name** | **str** | Supplier product name | [optional] 
**supplier_sku** | **str** | Supplier SKU | [optional] 
**vat_included_in_price** | **bool** | VAT included in price | [optional] 
**vat_percent** | **float** | VAT percent | [optional] 

## Example

```python
from iikocloud_client.models.item_unit import ItemUnit

# TODO update the JSON string below
json = "{}"
# create an instance of ItemUnit from a JSON string
item_unit_instance = ItemUnit.from_json(json)
# print the JSON string representation of the object
print(ItemUnit.to_json())

# convert the object into a dict
item_unit_dict = item_unit_instance.to_dict()
# create an instance of ItemUnit from a dict
item_unit_from_dict = ItemUnit.from_dict(item_unit_dict)
```
[[Back to Model list]](../README.md#documentation-for-models) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to README]](../README.md)


