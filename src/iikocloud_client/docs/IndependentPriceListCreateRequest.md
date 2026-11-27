# IndependentPriceListCreateRequest


## Properties

Name | Type | Description | Notes
------------ | ------------- | ------------- | -------------
**date_from** | **date** | Price list start date (YYYY-MM-DD) | [optional] 
**date_to** | **date** | Price list end date (YYYY-MM-DD). Omitted — until the next price list starts | [optional] 
**default_deviation_action** | **str** | Default action when the price deviates from the price list (corporation-wide setting): DISABLE_GREATER — disallow higher prices, DISABLE — disallow posting, NOTIFY — warn, NOT_NOTIFY — do not warn. Omitted — the current value is kept | [optional] 
**delete_with_same_date** | **bool** | Delete the existing price list with the same start date. Default false | [optional] 
**items** | [**List[IndependentPriceListItemRequest]**](IndependentPriceListItemRequest.md) | Price list items. At least one | [optional] 
**organization_id** | **UUID** | Organization identifier (GUID). Must be in the API key scope | [optional] 
**save_with_errors** | **bool** | Save the price list even if validation fails (messages are returned in messages). Default false — a validation error returns 400 | [optional] 

## Example

```python
from iikocloud_client.models.independent_price_list_create_request import IndependentPriceListCreateRequest

# TODO update the JSON string below
json = "{}"
# create an instance of IndependentPriceListCreateRequest from a JSON string
independent_price_list_create_request_instance = IndependentPriceListCreateRequest.from_json(json)
# print the JSON string representation of the object
print(IndependentPriceListCreateRequest.to_json())

# convert the object into a dict
independent_price_list_create_request_dict = independent_price_list_create_request_instance.to_dict()
# create an instance of IndependentPriceListCreateRequest from a dict
independent_price_list_create_request_from_dict = IndependentPriceListCreateRequest.from_dict(independent_price_list_create_request_dict)
```
[[Back to Model list]](../README.md#documentation-for-models) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to README]](../README.md)


