# DisassembleDocumentListItemV2


## Properties

Name | Type | Description | Notes
------------ | ------------- | ------------- | -------------
**comment** | **str** |  | [optional] 
**conception** | **str** |  | [optional] 
**var_date** | **str** |  | [optional] 
**date_created** | **str** |  | [optional] 
**date_modified** | **str** |  | [optional] 
**deleted** | **bool** |  | [optional] 
**document_id** | **str** |  | [optional] 
**is_editable** | **bool** |  | [optional] 
**items** | [**List[DisassembleDocumentGetItem]**](DisassembleDocumentGetItem.md) | List of document items | [optional] 
**number** | **str** |  | [optional] 
**processed** | **bool** |  | [optional] 
**revision** | **int** | Document revision — a monotonically increasing version number that grows on every change. In the list response it appears only when changed documents (revision) or full details (returnFullDetails) are requested | [optional] 
**storage_from** | **str** | Write-off storage identifier (GUID) | [optional] 
**storage_to** | **str** | Receipt storage identifier (GUID) | [optional] 
**sum** | **float** |  | [optional] 
**sum_without_vat** | **float** |  | [optional] 
**user_created** | **str** |  | [optional] 
**user_modified** | **str** |  | [optional] 

## Example

```python
from iikocloud_client.models.disassemble_document_list_item_v2 import DisassembleDocumentListItemV2

# TODO update the JSON string below
json = "{}"
# create an instance of DisassembleDocumentListItemV2 from a JSON string
disassemble_document_list_item_v2_instance = DisassembleDocumentListItemV2.from_json(json)
# print the JSON string representation of the object
print(DisassembleDocumentListItemV2.to_json())

# convert the object into a dict
disassemble_document_list_item_v2_dict = disassemble_document_list_item_v2_instance.to_dict()
# create an instance of DisassembleDocumentListItemV2 from a dict
disassemble_document_list_item_v2_from_dict = DisassembleDocumentListItemV2.from_dict(disassemble_document_list_item_v2_dict)
```
[[Back to Model list]](../README.md#documentation-for-models) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to README]](../README.md)


