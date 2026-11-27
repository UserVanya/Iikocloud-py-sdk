# DisassembleDocumentGetResponseV2


## Properties

Name | Type | Description | Notes
------------ | ------------- | ------------- | -------------
**amount** | **float** | Product quantity | [optional] 
**amount_unit** | **str** | Unit of measure identifier (GUID) | [optional] 
**comment** | **str** | Comment | [optional] 
**conception** | **str** | Concept identifier (GUID) | [optional] 
**var_date** | **str** | Document date and time (ISO 8601 YYYY-MM-DDThh:mm:ss.sss±hh:mm) | [optional] 
**date_created** | **str** | Document creation date (ISO 8601 YYYY-MM-DDThh:mm:ss.sss±hh:mm) | [optional] 
**date_modified** | **str** | Document last modification date (ISO 8601 YYYY-MM-DDThh:mm:ss.sss±hh:mm) | [optional] 
**document_id** | **str** | Document identifier (GUID) | [optional] 
**items** | [**List[DisassembleDocumentGetItem]**](DisassembleDocumentGetItem.md) | List of document items | [optional] 
**number** | **str** | Document number | [optional] 
**product** | **str** | Product identifier (GUID) | [optional] 
**revision** | **int** | Document revision — a monotonically increasing version number that grows on every change. In the list response it appears only when changed documents (revision) or full details (returnFullDetails) are requested | [optional] 
**status** | **str** | Document status (NEW — not processed, PROCESSED — processed, DELETED — deleted) | [optional] 
**storage_from** | **str** | Write-off storage identifier (GUID) | [optional] 
**storage_to** | **str** | Receipt storage identifier (GUID) | [optional] 
**user_created** | **str** | User who created the document (GUID) | [optional] 
**user_modified** | **str** | User who last modified the document (GUID) | [optional] 

## Example

```python
from iikocloud_client.models.disassemble_document_get_response_v2 import DisassembleDocumentGetResponseV2

# TODO update the JSON string below
json = "{}"
# create an instance of DisassembleDocumentGetResponseV2 from a JSON string
disassemble_document_get_response_v2_instance = DisassembleDocumentGetResponseV2.from_json(json)
# print the JSON string representation of the object
print(DisassembleDocumentGetResponseV2.to_json())

# convert the object into a dict
disassemble_document_get_response_v2_dict = disassemble_document_get_response_v2_instance.to_dict()
# create an instance of DisassembleDocumentGetResponseV2 from a dict
disassemble_document_get_response_v2_from_dict = DisassembleDocumentGetResponseV2.from_dict(disassemble_document_get_response_v2_dict)
```
[[Back to Model list]](../README.md#documentation-for-models) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to README]](../README.md)


