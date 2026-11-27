# ScheduleType


## Properties

Name | Type | Description | Notes
------------ | ------------- | ------------- | -------------
**code** | **str** | Code of the directory entry | [optional] 
**id** | **UUID** | UUID of the directory entry | [optional] 
**is_deleted** | **bool** | Whether the directory entry is deleted | [optional] 
**name** | **str** | Name of the directory entry | [optional] 

## Example

```python
from iikocloud_client.models.schedule_type import ScheduleType

# TODO update the JSON string below
json = "{}"
# create an instance of ScheduleType from a JSON string
schedule_type_instance = ScheduleType.from_json(json)
# print the JSON string representation of the object
print(ScheduleType.to_json())

# convert the object into a dict
schedule_type_dict = schedule_type_instance.to_dict()
# create an instance of ScheduleType from a dict
schedule_type_from_dict = ScheduleType.from_dict(schedule_type_dict)
```
[[Back to Model list]](../README.md#documentation-for-models) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to README]](../README.md)


