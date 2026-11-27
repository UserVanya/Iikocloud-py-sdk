# IndependentPriceListListResponse


## Properties

Name | Type | Description | Notes
------------ | ------------- | ------------- | -------------
**var_date** | **date** | Date the price list was requested for | [optional] 
**date_from** | **date** | Price list start date. null — there is no price list | [optional] 
**date_to** | **date** | Price list end date. null — indefinite | [optional] 
**items** | [**List[IndependentPriceListItem]**](IndependentPriceListItem.md) | Price list items | [optional] 
**limit** | **int** | Page size applied to the request | [optional] 
**offset** | **int** | Offset applied to the request | [optional] 
**price_list_id** | **UUID** | Internal price list identifier (GUID). null — there is no price list on the date. Required for update/delete | [optional] 
**revision** | **int** | Price list revision (for incremental sync) | [optional] 
**total_count** | **int** | Total number of price list items regardless of the page | [optional] 

## Example

```python
from iikocloud_client.models.independent_price_list_list_response import IndependentPriceListListResponse

# TODO update the JSON string below
json = "{}"
# create an instance of IndependentPriceListListResponse from a JSON string
independent_price_list_list_response_instance = IndependentPriceListListResponse.from_json(json)
# print the JSON string representation of the object
print(IndependentPriceListListResponse.to_json())

# convert the object into a dict
independent_price_list_list_response_dict = independent_price_list_list_response_instance.to_dict()
# create an instance of IndependentPriceListListResponse from a dict
independent_price_list_list_response_from_dict = IndependentPriceListListResponse.from_dict(independent_price_list_list_response_dict)
```
[[Back to Model list]](../README.md#documentation-for-models) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to README]](../README.md)


