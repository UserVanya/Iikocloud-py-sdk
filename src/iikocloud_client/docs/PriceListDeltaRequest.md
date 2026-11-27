# PriceListDeltaRequest


## Properties

Name | Type | Description | Notes
------------ | ------------- | ------------- | -------------
**include_next_prices** | **bool** | Include prices starting on the day after targetDate. Default false | [optional] 
**known_date** | **date** | Business day (YYYY-MM-DD) for which the client knows the price list with the same parameters. Used only when knownRevision &gt;&#x3D; 0; ignored when knownRevision &#x3D; -1 | [optional] 
**known_revision** | **int** | Revision of the previous response with the same parameters. Use -1 on the first request and whenever parameters change (default): the response is a full export and knownDate is ignored | [optional] 
**organization_id** | **UUID** | Organization identifier (GUID). Must be in the API key scope | [optional] 
**product_ids** | **List[UUID]** | Filter by products (GUID). Omitted — all products | [optional] 
**return_full_details** | **bool** | Full details mode: true — additionally returns product and store names. Default false | [optional] 
**schedule_ids** | **List[UUID]** | Filter by price schedules (GUID). Omitted — the base price list and all schedules; the empty GUID 00000000-0000-0000-0000-000000000000 in the list — include the base price list; specific GUIDs — only these schedules | [optional] 
**store_ids** | **List[UUID]** | Filter by stores (GUID). Omitted — all stores | [optional] 
**target_date** | **date** | Business day (YYYY-MM-DD) for which the price list is requested | [optional] 

## Example

```python
from iikocloud_client.models.price_list_delta_request import PriceListDeltaRequest

# TODO update the JSON string below
json = "{}"
# create an instance of PriceListDeltaRequest from a JSON string
price_list_delta_request_instance = PriceListDeltaRequest.from_json(json)
# print the JSON string representation of the object
print(PriceListDeltaRequest.to_json())

# convert the object into a dict
price_list_delta_request_dict = price_list_delta_request_instance.to_dict()
# create an instance of PriceListDeltaRequest from a dict
price_list_delta_request_from_dict = PriceListDeltaRequest.from_dict(price_list_delta_request_dict)
```
[[Back to Model list]](../README.md#documentation-for-models) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to README]](../README.md)


