# IndependentPriceListDeleteRequest


## Properties

Name | Type | Description | Notes
------------ | ------------- | ------------- | -------------
**organization_id** | **UUID** | Organization identifier (GUID). Must be in the API key scope | [optional] 
**price_list_id** | **UUID** | Identifier of the price list to delete (GUID) | [optional] 

## Example

```python
from iikocloud_client.models.independent_price_list_delete_request import IndependentPriceListDeleteRequest

# TODO update the JSON string below
json = "{}"
# create an instance of IndependentPriceListDeleteRequest from a JSON string
independent_price_list_delete_request_instance = IndependentPriceListDeleteRequest.from_json(json)
# print the JSON string representation of the object
print(IndependentPriceListDeleteRequest.to_json())

# convert the object into a dict
independent_price_list_delete_request_dict = independent_price_list_delete_request_instance.to_dict()
# create an instance of IndependentPriceListDeleteRequest from a dict
independent_price_list_delete_request_from_dict = IndependentPriceListDeleteRequest.from_dict(independent_price_list_delete_request_dict)
```
[[Back to Model list]](../README.md#documentation-for-models) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to README]](../README.md)


