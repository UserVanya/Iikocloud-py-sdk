# IndependentPriceListUpdateRequest


## Properties

Name | Type | Description | Notes
------------ | ------------- | ------------- | -------------
**date_from** | **date** | Price list start date (YYYY-MM-DD). Must match the start date of the price list being updated | [optional] 
**date_to** | **date** | Price list end date (YYYY-MM-DD). Omitted — until the next price list starts | [optional] 
**default_deviation_action** | **str** | Default action when the price deviates from the price list (corporation-wide setting): DISABLE_GREATER — disallow higher prices, DISABLE — disallow posting, NOTIFY — warn, NOT_NOTIFY — do not warn. Omitted — the current value is kept | [optional] 
**items** | [**List[IndependentPriceListItemRequest]**](IndependentPriceListItemRequest.md) | New price list items. Replaces the current items. At least one | [optional] 
**organization_id** | **UUID** | Organization identifier (GUID). Must be in the API key scope | [optional] 
**price_list_id** | **UUID** | Price list identifier (GUID) from independent-price-list/list | [optional] 
**save_with_errors** | **bool** | Save the price list even if validation fails. Default false | [optional] 

## Example

```python
from iikocloud_client.models.independent_price_list_update_request import IndependentPriceListUpdateRequest

# TODO update the JSON string below
json = "{}"
# create an instance of IndependentPriceListUpdateRequest from a JSON string
independent_price_list_update_request_instance = IndependentPriceListUpdateRequest.from_json(json)
# print the JSON string representation of the object
print(IndependentPriceListUpdateRequest.to_json())

# convert the object into a dict
independent_price_list_update_request_dict = independent_price_list_update_request_instance.to_dict()
# create an instance of IndependentPriceListUpdateRequest from a dict
independent_price_list_update_request_from_dict = IndependentPriceListUpdateRequest.from_dict(independent_price_list_update_request_dict)
```
[[Back to Model list]](../README.md#documentation-for-models) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to README]](../README.md)


