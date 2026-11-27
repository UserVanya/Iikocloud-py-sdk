# SubstitutionRecordGetResponse


## Properties

Name | Type | Description | Notes
------------ | ------------- | ------------- | -------------
**amount** | **float** | Product quantity | [optional] 
**amount_unit** | **str** | Unit of measure identifier (GUID) | [optional] 
**assembly_chart_writeoff** | **bool** |  | [optional] 
**comment** | **str** | Comment | [optional] 
**conception** | **str** | Concept identifier (GUID) | [optional] 
**var_date** | **str** | Document date and time (ISO 8601 YYYY-MM-DDThh:mm:ss.sss±hh:mm) | [optional] 
**date_created** | **str** | Document creation date (ISO 8601 YYYY-MM-DDThh:mm:ss.sss±hh:mm) | [optional] 
**date_modified** | **str** | Document last modification date (ISO 8601 YYYY-MM-DDThh:mm:ss.sss±hh:mm) | [optional] 
**document_id** | **str** | Document identifier (GUID) | [optional] 
**is_automatic** | **bool** | Automatic document creation flag | [optional] 
**is_editable** | **bool** | Editable flag. true — available for editing | [optional] 
**items** | [**List[SubstitutionRecordGetItem]**](SubstitutionRecordGetItem.md) | List of document items | [optional] 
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
from iikocloud_client.models.substitution_record_get_response import SubstitutionRecordGetResponse

# TODO update the JSON string below
json = "{}"
# create an instance of SubstitutionRecordGetResponse from a JSON string
substitution_record_get_response_instance = SubstitutionRecordGetResponse.from_json(json)
# print the JSON string representation of the object
print(SubstitutionRecordGetResponse.to_json())

# convert the object into a dict
substitution_record_get_response_dict = substitution_record_get_response_instance.to_dict()
# create an instance of SubstitutionRecordGetResponse from a dict
substitution_record_get_response_from_dict = SubstitutionRecordGetResponse.from_dict(substitution_record_get_response_dict)
```
[[Back to Model list]](../README.md#documentation-for-models) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to README]](../README.md)


