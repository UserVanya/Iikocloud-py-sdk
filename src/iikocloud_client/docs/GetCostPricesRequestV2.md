# GetCostPricesRequestV2

Request for warehouse accounting cost prices of nomenclature items as of a given date: a list of store–product pairs with a quantity factor and the accounting date

## Properties

Name | Type | Description | Notes
------------ | ------------- | ------------- | -------------
**var_date** | **datetime** | Accounting date of the cost price calculation in date-time format (ISO 8601, e.g. 2025-12-26T12:40:26.801+03:00) | 
**items** | [**List[PriceItemV2]**](PriceItemV2.md) | List of nomenclature items for cost price retrieval | 
**organization_id** | **UUID** | Organization identifier (GUID) | 

## Example

```python
from iikocloud_client.models.get_cost_prices_request_v2 import GetCostPricesRequestV2

# TODO update the JSON string below
json = "{}"
# create an instance of GetCostPricesRequestV2 from a JSON string
get_cost_prices_request_v2_instance = GetCostPricesRequestV2.from_json(json)
# print the JSON string representation of the object
print(GetCostPricesRequestV2.to_json())

# convert the object into a dict
get_cost_prices_request_v2_dict = get_cost_prices_request_v2_instance.to_dict()
# create an instance of GetCostPricesRequestV2 from a dict
get_cost_prices_request_v2_from_dict = GetCostPricesRequestV2.from_dict(get_cost_prices_request_v2_dict)
```
[[Back to Model list]](../README.md#documentation-for-models) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to README]](../README.md)


