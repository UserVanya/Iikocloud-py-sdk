# WriteoffDocumentCreateRequestV2


## Properties

Name | Type | Description | Notes
------------ | ------------- | ------------- | -------------
**comment** | **str** | Comment | [optional] 
**conception** | **str** | Concept identifier (GUID) | [optional] 
**var_date** | **str** | Document date and time (ISO 8601 YYYY-MM-DDThh:mm:ss.sss±hh:mm) | 
**document_id** | **str** | Document identifier (GUID) | [optional] 
**expense_account** | **str** | Expense account identifier (GUID) | 
**is_automatic** | **bool** | Automatic document creation flag | [optional] 
**is_editable** | **bool** | Editable flag. true — available for editing | [optional] 
**items** | [**List[WriteoffDocumentCreateItem]**](WriteoffDocumentCreateItem.md) | List of document items | 
**number** | **str** | Document number | [optional] 
**organization_id** | **str** | Organization identifier (GUID) | 
**storage_from** | **str** | Write-off storage identifier (GUID) | 

## Example

```python
from iikocloud_client.models.writeoff_document_create_request_v2 import WriteoffDocumentCreateRequestV2

# TODO update the JSON string below
json = "{}"
# create an instance of WriteoffDocumentCreateRequestV2 from a JSON string
writeoff_document_create_request_v2_instance = WriteoffDocumentCreateRequestV2.from_json(json)
# print the JSON string representation of the object
print(WriteoffDocumentCreateRequestV2.to_json())

# convert the object into a dict
writeoff_document_create_request_v2_dict = writeoff_document_create_request_v2_instance.to_dict()
# create an instance of WriteoffDocumentCreateRequestV2 from a dict
writeoff_document_create_request_v2_from_dict = WriteoffDocumentCreateRequestV2.from_dict(writeoff_document_create_request_v2_dict)
```
[[Back to Model list]](../README.md#documentation-for-models) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to README]](../README.md)


