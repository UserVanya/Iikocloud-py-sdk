# AlcoholClass


## Properties

Name | Type | Description | Notes
------------ | ------------- | ------------- | -------------
**code** | **str** | Code of the directory entry | [optional] 
**id** | **UUID** | UUID of the directory entry | [optional] 
**is_deleted** | **bool** | Whether the directory entry is deleted | [optional] 
**name** | **str** | Name of the directory entry | [optional] 

## Example

```python
from iikocloud_client.models.alcohol_class import AlcoholClass

# TODO update the JSON string below
json = "{}"
# create an instance of AlcoholClass from a JSON string
alcohol_class_instance = AlcoholClass.from_json(json)
# print the JSON string representation of the object
print(AlcoholClass.to_json())

# convert the object into a dict
alcohol_class_dict = alcohol_class_instance.to_dict()
# create an instance of AlcoholClass from a dict
alcohol_class_from_dict = AlcoholClass.from_dict(alcohol_class_dict)
```
[[Back to Model list]](../README.md#documentation-for-models) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to README]](../README.md)


