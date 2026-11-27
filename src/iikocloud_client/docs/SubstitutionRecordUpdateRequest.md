# SubstitutionRecordUpdateRequest


## Properties

Name | Type | Description | Notes
------------ | ------------- | ------------- | -------------
**amount** | **float** | Product quantity | 
**amount_unit** | **str** | Unit of measure identifier (GUID) | 
**assembly_chart_writeoff** | **bool** |  | [optional] 
**comment** | **str** | Comment | [optional] 
**conception** | **str** | Concept identifier (GUID) | [optional] 
**var_date** | **str** | Document date and time (ISO 8601 YYYY-MM-DDThh:mm:ss.sss±hh:mm) | 
**document_id** | **str** | Document identifier (GUID) | 
**is_automatic** | **bool** | Automatic document creation flag | [optional] 
**is_editable** | **bool** | Editable flag. true — available for editing | [optional] 
**items** | [**List[SubstitutionRecordCreateItem]**](SubstitutionRecordCreateItem.md) | List of document items | 
**number** | **str** | Document number | 
**organization_id** | **str** | Organization identifier (GUID) | 
**product** | **str** | Product identifier (GUID) | 
**storage_from** | **str** | Write-off storage identifier (GUID) | 
**storage_to** | **str** | Receipt storage identifier (GUID) | 

## Example

```python
from iikocloud_client.models.substitution_record_update_request import SubstitutionRecordUpdateRequest

# TODO update the JSON string below
json = "{}"
# create an instance of SubstitutionRecordUpdateRequest from a JSON string
substitution_record_update_request_instance = SubstitutionRecordUpdateRequest.from_json(json)
# print the JSON string representation of the object
print(SubstitutionRecordUpdateRequest.to_json())

# convert the object into a dict
substitution_record_update_request_dict = substitution_record_update_request_instance.to_dict()
# create an instance of SubstitutionRecordUpdateRequest from a dict
substitution_record_update_request_from_dict = SubstitutionRecordUpdateRequest.from_dict(substitution_record_update_request_dict)
```
[[Back to Model list]](../README.md#documentation-for-models) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to README]](../README.md)


