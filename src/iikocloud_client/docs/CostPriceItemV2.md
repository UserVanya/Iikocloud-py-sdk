# CostPriceItemV2

Accounting cost price of an item in a store as of a given date

## Properties

Name | Type | Description | Notes
------------ | ------------- | ------------- | -------------
**cost_price** | **float** | Cost price for the specified quantity (monetary value). This is the warehouse accounting price, not the reference product cost (the costPrice field in the nomenclature response) | [optional] 
**is_evaluative** | **bool** | Estimated price flag | [optional] 
**product_id** | **UUID** | Product identifier (GUID) | [optional] 
**product_size_id** | **UUID** | Product size identifier (GUID) | [optional] 
**quantity_factor** | **float** | Quantity factor from the request | [optional] 
**store_id** | **UUID** | Store identifier (GUID) | [optional] 

## Example

```python
from iikocloud_client.models.cost_price_item_v2 import CostPriceItemV2

# TODO update the JSON string below
json = "{}"
# create an instance of CostPriceItemV2 from a JSON string
cost_price_item_v2_instance = CostPriceItemV2.from_json(json)
# print the JSON string representation of the object
print(CostPriceItemV2.to_json())

# convert the object into a dict
cost_price_item_v2_dict = cost_price_item_v2_instance.to_dict()
# create an instance of CostPriceItemV2 from a dict
cost_price_item_v2_from_dict = CostPriceItemV2.from_dict(cost_price_item_v2_dict)
```
[[Back to Model list]](../README.md#documentation-for-models) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to README]](../README.md)


