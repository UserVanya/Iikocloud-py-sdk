# GetCostPricesResponseV2

Accounting cost prices for the requested items; items with no cost price are returned in problemItems

## Properties

Name | Type | Description | Notes
------------ | ------------- | ------------- | -------------
**items** | [**List[CostPriceItemV2]**](CostPriceItemV2.md) | List of item cost prices | [optional] 
**problem_items** | [**List[PriceItemV2]**](PriceItemV2.md) | List of problem items | [optional] 

## Example

```python
from iikocloud_client.models.get_cost_prices_response_v2 import GetCostPricesResponseV2

# TODO update the JSON string below
json = "{}"
# create an instance of GetCostPricesResponseV2 from a JSON string
get_cost_prices_response_v2_instance = GetCostPricesResponseV2.from_json(json)
# print the JSON string representation of the object
print(GetCostPricesResponseV2.to_json())

# convert the object into a dict
get_cost_prices_response_v2_dict = get_cost_prices_response_v2_instance.to_dict()
# create an instance of GetCostPricesResponseV2 from a dict
get_cost_prices_response_v2_from_dict = GetCostPricesResponseV2.from_dict(get_cost_prices_response_v2_dict)
```
[[Back to Model list]](../README.md#documentation-for-models) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to README]](../README.md)


