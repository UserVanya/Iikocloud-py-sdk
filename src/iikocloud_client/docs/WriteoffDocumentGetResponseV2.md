# WriteoffDocumentGetResponseV2


## Properties

Name | Type | Description | Notes
------------ | ------------- | ------------- | -------------
**comment** | **str** | Comment | [optional] 
**conception** | **str** | Concept identifier (GUID) | [optional] 
**var_date** | **str** | Document date and time (ISO 8601 YYYY-MM-DDThh:mm:ss.sss±hh:mm) | [optional] 
**date_created** | **str** | Document creation date (ISO 8601 YYYY-MM-DDThh:mm:ss.sss±hh:mm) | [optional] 
**date_modified** | **str** | Document last modification date (ISO 8601 YYYY-MM-DDThh:mm:ss.sss±hh:mm) | [optional] 
**document_id** | **str** | Document identifier (GUID) | [optional] 
**expense_account** | **str** | Expense account identifier (GUID) | [optional] 
**is_automatic** | **bool** | Automatic document creation flag | [optional] 
**is_editable** | **bool** | Editable flag. true — available for editing | [optional] 
**items** | [**List[WriteoffDocumentGetItem]**](WriteoffDocumentGetItem.md) | List of document items | [optional] 
**number** | **str** | Document number | [optional] 
**revision** | **int** | Document revision — a monotonically increasing version number that grows on every change. In the list response it appears only when changed documents (revision) or full details (returnFullDetails) are requested | [optional] 
**status** | **str** | Document status (NEW — not processed, PROCESSED — processed, DELETED — deleted) | [optional] 
**storage_from** | **str** | Write-off storage identifier (GUID) | [optional] 
**user_created** | **str** | User who created the document (GUID) | [optional] 
**user_modified** | **str** | User who last modified the document (GUID) | [optional] 

## Example

```python
from iikocloud_client.models.writeoff_document_get_response_v2 import WriteoffDocumentGetResponseV2

# TODO update the JSON string below
json = "{}"
# create an instance of WriteoffDocumentGetResponseV2 from a JSON string
writeoff_document_get_response_v2_instance = WriteoffDocumentGetResponseV2.from_json(json)
# print the JSON string representation of the object
print(WriteoffDocumentGetResponseV2.to_json())

# convert the object into a dict
writeoff_document_get_response_v2_dict = writeoff_document_get_response_v2_instance.to_dict()
# create an instance of WriteoffDocumentGetResponseV2 from a dict
writeoff_document_get_response_v2_from_dict = WriteoffDocumentGetResponseV2.from_dict(writeoff_document_get_response_v2_dict)
```
[[Back to Model list]](../README.md#documentation-for-models) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to README]](../README.md)


