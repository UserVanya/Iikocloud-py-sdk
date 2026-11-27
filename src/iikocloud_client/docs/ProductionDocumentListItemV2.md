# ProductionDocumentListItemV2


## Properties

Name | Type | Description | Notes
------------ | ------------- | ------------- | -------------
**comment** | **str** | Comment | [optional] 
**conception** | **str** | Concept identifier (GUID) | [optional] 
**var_date** | **str** | Document date and time (ISO 8601 YYYY-MM-DDThh:mm:ss.sss±hh:mm) | [optional] 
**date_created** | **str** | Document creation date (ISO 8601 YYYY-MM-DDThh:mm:ss.sss±hh:mm) | [optional] 
**date_modified** | **str** | Document last modification date (ISO 8601 YYYY-MM-DDThh:mm:ss.sss±hh:mm) | [optional] 
**deleted** | **bool** | Flag indicating that the document is deleted | [optional] 
**document_id** | **str** | Document identifier (GUID) | [optional] 
**is_editable** | **bool** | Editable flag. true — available for editing | [optional] 
**items** | [**List[ProductionDocumentGetItem]**](ProductionDocumentGetItem.md) | List of document items | [optional] 
**number** | **str** | Document number | [optional] 
**processed** | **bool** | Flag indicating that the document is processed | [optional] 
**revision** | **int** | Document revision — a monotonically increasing version number that grows on every change. In the list response it appears only when changed documents (revision) or full details (returnFullDetails) are requested | [optional] 
**storage_from** | **str** | Write-off storage identifier (GUID) | [optional] 
**storage_to** | **str** | Receipt storage identifier (GUID) | [optional] 
**sum** | **float** | Amount including VAT. Required if price is not specified | [optional] 
**sum_without_vat** | **float** | Amount excluding VAT | [optional] 
**user_created** | **str** | User who created the document (GUID) | [optional] 
**user_modified** | **str** | User who last modified the document (GUID) | [optional] 

## Example

```python
from iikocloud_client.models.production_document_list_item_v2 import ProductionDocumentListItemV2

# TODO update the JSON string below
json = "{}"
# create an instance of ProductionDocumentListItemV2 from a JSON string
production_document_list_item_v2_instance = ProductionDocumentListItemV2.from_json(json)
# print the JSON string representation of the object
print(ProductionDocumentListItemV2.to_json())

# convert the object into a dict
production_document_list_item_v2_dict = production_document_list_item_v2_instance.to_dict()
# create an instance of ProductionDocumentListItemV2 from a dict
production_document_list_item_v2_from_dict = ProductionDocumentListItemV2.from_dict(production_document_list_item_v2_dict)
```
[[Back to Model list]](../README.md#documentation-for-models) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to README]](../README.md)


