# ScheduleUpdateRequest


## Properties

Name | Type | Description | Notes
------------ | ------------- | ------------- | -------------
**date_from** | **datetime** | Schedule start. Rounded to a minute | [optional] 
**date_to** | **datetime** | Schedule end. Rounded to a minute | [optional] 
**id** | **UUID** | Schedule UUID | 
**non_paid_minutes** | **int** | Non-paid time (break) in minutes | [optional] 
**organization_id** | **UUID** | Organization UUID (departmentId in iikoServer) | 
**role_id** | **UUID** | UUID of the role assigned to the schedule | [optional] 
**schedule_type_id** | **UUID** | Schedule type UUID | [optional] 

## Example

```python
from iikocloud_client.models.schedule_update_request import ScheduleUpdateRequest

# TODO update the JSON string below
json = "{}"
# create an instance of ScheduleUpdateRequest from a JSON string
schedule_update_request_instance = ScheduleUpdateRequest.from_json(json)
# print the JSON string representation of the object
print(ScheduleUpdateRequest.to_json())

# convert the object into a dict
schedule_update_request_dict = schedule_update_request_instance.to_dict()
# create an instance of ScheduleUpdateRequest from a dict
schedule_update_request_from_dict = ScheduleUpdateRequest.from_dict(schedule_update_request_dict)
```
[[Back to Model list]](../README.md#documentation-for-models) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to README]](../README.md)


