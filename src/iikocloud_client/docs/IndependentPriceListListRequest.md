# IndependentPriceListListRequest


## Properties

Name | Type | Description | Notes
------------ | ------------- | ------------- | -------------
**var_date** | **date** | Date (YYYY-MM-DD) the active internal price list is requested for | [optional] 
**limit** | **int** | Maximum number of items in the response. Default 50, maximum 1000 | [optional] 
**offset** | **int** | Number of items to skip. Default 0 | [optional] 
**organization_id** | **UUID** | Organization identifier (GUID). Must be in the API key scope | [optional] 

## Example

```python
from iikocloud_client.models.independent_price_list_list_request import IndependentPriceListListRequest

# TODO update the JSON string below
json = "{}"
# create an instance of IndependentPriceListListRequest from a JSON string
independent_price_list_list_request_instance = IndependentPriceListListRequest.from_json(json)
# print the JSON string representation of the object
print(IndependentPriceListListRequest.to_json())

# convert the object into a dict
independent_price_list_list_request_dict = independent_price_list_list_request_instance.to_dict()
# create an instance of IndependentPriceListListRequest from a dict
independent_price_list_list_request_from_dict = IndependentPriceListListRequest.from_dict(independent_price_list_list_request_dict)
```
[[Back to Model list]](../README.md#documentation-for-models) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to README]](../README.md)


