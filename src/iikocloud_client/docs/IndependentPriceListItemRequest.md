# IndependentPriceListItemRequest


## Properties

Name | Type | Description | Notes
------------ | ------------- | ------------- | -------------
**allowable_price_deviation** | **float** | Allowed price deviation, %. Default 10 | [optional] 
**container_id** | **UUID** | Container identifier of our product (GUID). 00000000-0000-0000-0000-000000000000 — no container | [optional] 
**native_product_id** | **UUID** | Our product identifier (GUID) | [optional] 
**price** | **float** | Purchase price | [optional] 

## Example

```python
from iikocloud_client.models.independent_price_list_item_request import IndependentPriceListItemRequest

# TODO update the JSON string below
json = "{}"
# create an instance of IndependentPriceListItemRequest from a JSON string
independent_price_list_item_request_instance = IndependentPriceListItemRequest.from_json(json)
# print the JSON string representation of the object
print(IndependentPriceListItemRequest.to_json())

# convert the object into a dict
independent_price_list_item_request_dict = independent_price_list_item_request_instance.to_dict()
# create an instance of IndependentPriceListItemRequest from a dict
independent_price_list_item_request_from_dict = IndependentPriceListItemRequest.from_dict(independent_price_list_item_request_dict)
```
[[Back to Model list]](../README.md#documentation-for-models) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to README]](../README.md)


