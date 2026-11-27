# NutritionComponent


## Properties

Name | Type | Description | Notes
------------ | ------------- | ------------- | -------------
**code** | **str** | Code of the directory entry | [optional] 
**id** | **UUID** | UUID of the directory entry | [optional] 
**is_deleted** | **bool** | Whether the directory entry is deleted | [optional] 
**name** | **str** | Name of the directory entry | [optional] 

## Example

```python
from iikocloud_client.models.nutrition_component import NutritionComponent

# TODO update the JSON string below
json = "{}"
# create an instance of NutritionComponent from a JSON string
nutrition_component_instance = NutritionComponent.from_json(json)
# print the JSON string representation of the object
print(NutritionComponent.to_json())

# convert the object into a dict
nutrition_component_dict = nutrition_component_instance.to_dict()
# create an instance of NutritionComponent from a dict
nutrition_component_from_dict = NutritionComponent.from_dict(nutrition_component_dict)
```
[[Back to Model list]](../README.md#documentation-for-models) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to README]](../README.md)


