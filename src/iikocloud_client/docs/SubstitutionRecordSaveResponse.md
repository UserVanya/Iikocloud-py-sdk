# SubstitutionRecordSaveResponse


## Properties

Name | Type | Description | Notes
------------ | ------------- | ------------- | -------------
**document_id** | **str** | Document identifier (GUID) | [optional] 
**document_number** | **str** | Document number | [optional] 
**message** | **str** | Operation result message | [optional] 

## Example

```python
from iikocloud_client.models.substitution_record_save_response import SubstitutionRecordSaveResponse

# TODO update the JSON string below
json = "{}"
# create an instance of SubstitutionRecordSaveResponse from a JSON string
substitution_record_save_response_instance = SubstitutionRecordSaveResponse.from_json(json)
# print the JSON string representation of the object
print(SubstitutionRecordSaveResponse.to_json())

# convert the object into a dict
substitution_record_save_response_dict = substitution_record_save_response_instance.to_dict()
# create an instance of SubstitutionRecordSaveResponse from a dict
substitution_record_save_response_from_dict = SubstitutionRecordSaveResponse.from_dict(substitution_record_save_response_dict)
```
[[Back to Model list]](../README.md#documentation-for-models) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to README]](../README.md)


