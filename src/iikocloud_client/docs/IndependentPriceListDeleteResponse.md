# IndependentPriceListDeleteResponse


## Properties

Name | Type | Description | Notes
------------ | ------------- | ------------- | -------------
**price_list_id** | **UUID** | Deleted price list identifier (GUID) | [optional] 

## Example

```python
from iikocloud_client.models.independent_price_list_delete_response import IndependentPriceListDeleteResponse

# TODO update the JSON string below
json = "{}"
# create an instance of IndependentPriceListDeleteResponse from a JSON string
independent_price_list_delete_response_instance = IndependentPriceListDeleteResponse.from_json(json)
# print the JSON string representation of the object
print(IndependentPriceListDeleteResponse.to_json())

# convert the object into a dict
independent_price_list_delete_response_dict = independent_price_list_delete_response_instance.to_dict()
# create an instance of IndependentPriceListDeleteResponse from a dict
independent_price_list_delete_response_from_dict = IndependentPriceListDeleteResponse.from_dict(independent_price_list_delete_response_dict)
```
[[Back to Model list]](../README.md#documentation-for-models) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to README]](../README.md)


