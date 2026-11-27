# SubstitutionRecordCreateItem


## Properties

Name | Type | Description | Notes
------------ | ------------- | ------------- | -------------
**amount** | **float** | Product quantity | 
**amount_unit** | **str** | Unit of measure identifier (GUID) | [optional] 
**num** | **int** | Item sequence number | 
**product** | **str** | Product identifier (GUID) | 
**product_size** | **str** | Product size identifier (GUID) | [optional] 

## Example

```python
from iikocloud_client.models.substitution_record_create_item import SubstitutionRecordCreateItem

# TODO update the JSON string below
json = "{}"
# create an instance of SubstitutionRecordCreateItem from a JSON string
substitution_record_create_item_instance = SubstitutionRecordCreateItem.from_json(json)
# print the JSON string representation of the object
print(SubstitutionRecordCreateItem.to_json())

# convert the object into a dict
substitution_record_create_item_dict = substitution_record_create_item_instance.to_dict()
# create an instance of SubstitutionRecordCreateItem from a dict
substitution_record_create_item_from_dict = SubstitutionRecordCreateItem.from_dict(substitution_record_create_item_dict)
```
[[Back to Model list]](../README.md#documentation-for-models) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to README]](../README.md)


