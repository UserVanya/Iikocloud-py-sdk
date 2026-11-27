# PriceListDeltaResponse


## Properties

Name | Type | Description | Notes
------------ | ------------- | ------------- | -------------
**deleted_item_ids** | **List[UUID]** | Deleted price list item identifiers (GUID). Identifiers missing in the client cache are ignored | [optional] 
**items** | [**List[PriceListDeltaItem]**](PriceListDeltaItem.md) | Price list items: valid on targetDate, changed and no longer valid (for such items dateTo is not later than targetDate — remove them from the local cache) | [optional] 
**revision** | **int** | Response revision. Pass it as knownRevision of the next request | [optional] 
**target_date** | **date** | Business day the price list is calculated for | [optional] 
**update_type** | **str** | Export type: FULL — the whole price list (the client must clear its local cache before applying), DIFF — a delta to a known revision | [optional] 

## Example

```python
from iikocloud_client.models.price_list_delta_response import PriceListDeltaResponse

# TODO update the JSON string below
json = "{}"
# create an instance of PriceListDeltaResponse from a JSON string
price_list_delta_response_instance = PriceListDeltaResponse.from_json(json)
# print the JSON string representation of the object
print(PriceListDeltaResponse.to_json())

# convert the object into a dict
price_list_delta_response_dict = price_list_delta_response_instance.to_dict()
# create an instance of PriceListDeltaResponse from a dict
price_list_delta_response_from_dict = PriceListDeltaResponse.from_dict(price_list_delta_response_dict)
```
[[Back to Model list]](../README.md#documentation-for-models) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to README]](../README.md)


