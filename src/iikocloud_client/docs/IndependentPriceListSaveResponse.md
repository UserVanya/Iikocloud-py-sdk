# IndependentPriceListSaveResponse


## Properties

Name | Type | Description | Notes
------------ | ------------- | ------------- | -------------
**messages** | **List[str]** | Validation messages | [optional] 
**price_list_id** | **UUID** | Saved price list identifier (GUID) | [optional] 

## Example

```python
from iikocloud_client.models.independent_price_list_save_response import IndependentPriceListSaveResponse

# TODO update the JSON string below
json = "{}"
# create an instance of IndependentPriceListSaveResponse from a JSON string
independent_price_list_save_response_instance = IndependentPriceListSaveResponse.from_json(json)
# print the JSON string representation of the object
print(IndependentPriceListSaveResponse.to_json())

# convert the object into a dict
independent_price_list_save_response_dict = independent_price_list_save_response_instance.to_dict()
# create an instance of IndependentPriceListSaveResponse from a dict
independent_price_list_save_response_from_dict = IndependentPriceListSaveResponse.from_dict(independent_price_list_save_response_dict)
```
[[Back to Model list]](../README.md#documentation-for-models) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to README]](../README.md)


