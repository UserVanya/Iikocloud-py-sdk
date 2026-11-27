# DisassembleDocumentCreateRequestV2


## Properties

Name | Type | Description | Notes
------------ | ------------- | ------------- | -------------
**amount** | **float** | Product quantity | 
**amount_unit** | **str** | Unit of measure identifier (GUID) | [optional] 
**comment** | **str** | Comment | [optional] 
**conception** | **str** | Concept identifier (GUID) | [optional] 
**var_date** | **str** | Document date and time (ISO 8601 YYYY-MM-DDThh:mm:ss.sss±hh:mm) | 
**document_id** | **str** |  | [optional] 
**items** | [**List[DisassembleDocumentCreateItem]**](DisassembleDocumentCreateItem.md) | List of document items | 
**number** | **str** | Document number | [optional] 
**organization_id** | **str** | Organization identifier (GUID) | 
**product** | **str** | Product identifier (GUID) | 
**storage_from** | **str** | Write-off storage identifier (GUID) | 
**storage_to** | **str** | Receipt storage identifier (GUID) | 

## Example

```python
from iikocloud_client.models.disassemble_document_create_request_v2 import DisassembleDocumentCreateRequestV2

# TODO update the JSON string below
json = "{}"
# create an instance of DisassembleDocumentCreateRequestV2 from a JSON string
disassemble_document_create_request_v2_instance = DisassembleDocumentCreateRequestV2.from_json(json)
# print the JSON string representation of the object
print(DisassembleDocumentCreateRequestV2.to_json())

# convert the object into a dict
disassemble_document_create_request_v2_dict = disassemble_document_create_request_v2_instance.to_dict()
# create an instance of DisassembleDocumentCreateRequestV2 from a dict
disassemble_document_create_request_v2_from_dict = DisassembleDocumentCreateRequestV2.from_dict(disassemble_document_create_request_v2_dict)
```
[[Back to Model list]](../README.md#documentation-for-models) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to README]](../README.md)


