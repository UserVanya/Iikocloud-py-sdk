# IndependentPriceListItem


## Properties

Name | Type | Description | Notes
------------ | ------------- | ------------- | -------------
**allowable_price_deviation** | **float** | Allowed price deviation, %. null — deviation is not set | [optional] 
**container_id** | **UUID** | Product container identifier (GUID). null — the price is set without a container | [optional] 
**price** | **float** | Purchase price | [optional] 
**product_id** | **UUID** | Product identifier (GUID) | [optional] 

## Example

```python
from iikocloud_client.models.independent_price_list_item import IndependentPriceListItem

# TODO update the JSON string below
json = "{}"
# create an instance of IndependentPriceListItem from a JSON string
independent_price_list_item_instance = IndependentPriceListItem.from_json(json)
# print the JSON string representation of the object
print(IndependentPriceListItem.to_json())

# convert the object into a dict
independent_price_list_item_dict = independent_price_list_item_instance.to_dict()
# create an instance of IndependentPriceListItem from a dict
independent_price_list_item_from_dict = IndependentPriceListItem.from_dict(independent_price_list_item_dict)
```
[[Back to Model list]](../README.md#documentation-for-models) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to README]](../README.md)


