# SubstitutionRecordListItem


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
**items** | [**List[SubstitutionRecordGetItem]**](SubstitutionRecordGetItem.md) | List of document items | [optional] 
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
from iikocloud_client.models.substitution_record_list_item import SubstitutionRecordListItem

# TODO update the JSON string below
json = "{}"
# create an instance of SubstitutionRecordListItem from a JSON string
substitution_record_list_item_instance = SubstitutionRecordListItem.from_json(json)
# print the JSON string representation of the object
print(SubstitutionRecordListItem.to_json())

# convert the object into a dict
substitution_record_list_item_dict = substitution_record_list_item_instance.to_dict()
# create an instance of SubstitutionRecordListItem from a dict
substitution_record_list_item_from_dict = SubstitutionRecordListItem.from_dict(substitution_record_list_item_dict)
```
[[Back to Model list]](../README.md#documentation-for-models) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to README]](../README.md)


