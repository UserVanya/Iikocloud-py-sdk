# PriceItemV2

Cost price request item: store, product, and quantity factor

## Properties

Name | Type | Description | Notes
------------ | ------------- | ------------- | -------------
**product_id** | **UUID** | Product identifier (GUID) | 
**quantity_factor** | **float** | Quantity factor for which the cost price is requested (a number greater than 0) | 
**store_id** | **UUID** | Store identifier (GUID) | 

## Example

```python
from iikocloud_client.models.price_item_v2 import PriceItemV2

# TODO update the JSON string below
json = "{}"
# create an instance of PriceItemV2 from a JSON string
price_item_v2_instance = PriceItemV2.from_json(json)
# print the JSON string representation of the object
print(PriceItemV2.to_json())

# convert the object into a dict
price_item_v2_dict = price_item_v2_instance.to_dict()
# create an instance of PriceItemV2 from a dict
price_item_v2_from_dict = PriceItemV2.from_dict(price_item_v2_dict)
```
[[Back to Model list]](../README.md#documentation-for-models) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to README]](../README.md)


