# ProductionDocumentUpdateRequestV2


## Properties

Name | Type | Description | Notes
------------ | ------------- | ------------- | -------------
**comment** | **str** | Comment | [optional] 
**conception** | **str** | Concept identifier (GUID) | [optional] 
**var_date** | **str** | Document date and time (ISO 8601 YYYY-MM-DDThh:mm:ss.sss±hh:mm) | 
**document_id** | **str** | Document identifier (GUID) | 
**is_automatic** | **bool** | Automatic document creation flag | [optional] 
**is_editable** | **bool** | Editable flag. true — available for editing | [optional] 
**items** | [**List[ProductionDocumentCreateItem]**](ProductionDocumentCreateItem.md) | List of document items | 
**number** | **str** | Document number | 
**organization_id** | **str** | Organization identifier (GUID) | 
**storage_from** | **str** | Write-off storage identifier (GUID) | 
**storage_to** | **str** | Receipt storage identifier (GUID) | 

## Example

```python
from iikocloud_client.models.production_document_update_request_v2 import ProductionDocumentUpdateRequestV2

# TODO update the JSON string below
json = "{}"
# create an instance of ProductionDocumentUpdateRequestV2 from a JSON string
production_document_update_request_v2_instance = ProductionDocumentUpdateRequestV2.from_json(json)
# print the JSON string representation of the object
print(ProductionDocumentUpdateRequestV2.to_json())

# convert the object into a dict
production_document_update_request_v2_dict = production_document_update_request_v2_instance.to_dict()
# create an instance of ProductionDocumentUpdateRequestV2 from a dict
production_document_update_request_v2_from_dict = ProductionDocumentUpdateRequestV2.from_dict(production_document_update_request_v2_dict)
```
[[Back to Model list]](../README.md#documentation-for-models) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to README]](../README.md)


