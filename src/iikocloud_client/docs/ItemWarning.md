# ItemWarning


## Properties

Name | Type | Description | Notes
------------ | ------------- | ------------- | -------------
**engine_code** | **str** | Source code | [optional] 
**stage_code** | **str** | Stage code | [optional] 
**warning_code** | **str** | Warning code | [optional] 
**warning_parameters** | **List[str]** | Warning parameters | [optional] 

## Example

```python
from iikocloud_client.models.item_warning import ItemWarning

# TODO update the JSON string below
json = "{}"
# create an instance of ItemWarning from a JSON string
item_warning_instance = ItemWarning.from_json(json)
# print the JSON string representation of the object
print(ItemWarning.to_json())

# convert the object into a dict
item_warning_dict = item_warning_instance.to_dict()
# create an instance of ItemWarning from a dict
item_warning_from_dict = ItemWarning.from_dict(item_warning_dict)
```
[[Back to Model list]](../README.md#documentation-for-models) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to README]](../README.md)


