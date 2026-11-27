# StockOperationsCalculateRequest


## Properties

Name | Type | Description | Notes
------------ | ------------- | ------------- | -------------
**date_from** | **datetime** | Period start inclusive in RFC 3339 format; timezone offset is optional (UTC when omitted) | 
**date_to** | **datetime** | Period end inclusive in RFC 3339 format; timezone offset is optional (UTC when omitted) | 
**limit** | **int** | Number of records per page from 0 to 10000; 1000 by default; 0 returns only totalCount | [optional] 
**offset** | **int** | Number of skipped records; non-negative; 0 by default | [optional] 
**operation_types** | **List[str]** | Movement document types: INCOMING_INVOICE, INCOMING_RETURNED_INVOICE, OUTGOING_INVOICE, SALES_DOCUMENT, RETURNED_INVOICE, INTERNAL_TRANSFER, PRODUCTION_DOCUMENT, DISASSEMBLE_DOCUMENT, TRANSFORMATION_DOCUMENT, WRITEOFF_DOCUMENT; when omitted — all types | [optional] 
**organization_ids** | **List[UUID]** | Organization identifiers (GUID); when omitted — all organizations in the API key scope, when provided — intersection with the scope. Non-empty unique array of up to 1000 items | [optional] 
**product_group_ids** | **List[UUID]** | Product group identifiers (GUID); products of these groups are included recursively with subgroups. Non-empty unique array of up to 1000 items | [optional] 
**product_ids** | **List[UUID]** | Product identifiers (GUID); when omitted — all products. Non-empty unique array of up to 1000 items | [optional] 
**return_full_details** | **bool** | Enables the extended response with reference names, counterparty and comment; false by default | [optional] 
**store_ids** | **List[UUID]** | Store identifiers (GUID); when omitted — all stores. Non-empty unique array of up to 1000 items | [optional] 

## Example

```python
from iikocloud_client.models.stock_operations_calculate_request import StockOperationsCalculateRequest

# TODO update the JSON string below
json = "{}"
# create an instance of StockOperationsCalculateRequest from a JSON string
stock_operations_calculate_request_instance = StockOperationsCalculateRequest.from_json(json)
# print the JSON string representation of the object
print(StockOperationsCalculateRequest.to_json())

# convert the object into a dict
stock_operations_calculate_request_dict = stock_operations_calculate_request_instance.to_dict()
# create an instance of StockOperationsCalculateRequest from a dict
stock_operations_calculate_request_from_dict = StockOperationsCalculateRequest.from_dict(stock_operations_calculate_request_dict)
```
[[Back to Model list]](../README.md#documentation-for-models) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to README]](../README.md)


