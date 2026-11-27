# ScheduleDeleteResponse


## Properties

Name | Type | Description | Notes
------------ | ------------- | ------------- | -------------
**deleted** | **bool** | true after deletion | [optional] 
**id** | **UUID** | Schedule UUID | [optional] 

## Example

```python
from iikocloud_client.models.schedule_delete_response import ScheduleDeleteResponse

# TODO update the JSON string below
json = "{}"
# create an instance of ScheduleDeleteResponse from a JSON string
schedule_delete_response_instance = ScheduleDeleteResponse.from_json(json)
# print the JSON string representation of the object
print(ScheduleDeleteResponse.to_json())

# convert the object into a dict
schedule_delete_response_dict = schedule_delete_response_instance.to_dict()
# create an instance of ScheduleDeleteResponse from a dict
schedule_delete_response_from_dict = ScheduleDeleteResponse.from_dict(schedule_delete_response_dict)
```
[[Back to Model list]](../README.md#documentation-for-models) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to README]](../README.md)


