# ScheduleCreateRequest


## Properties

Name | Type | Description | Notes
------------ | ------------- | ------------- | -------------
**date_from** | **datetime** | Schedule start. Rounded to a minute | 
**date_to** | **datetime** | Schedule end. Rounded to a minute | 
**employee_id** | **UUID** | Employee UUID | 
**non_paid_minutes** | **int** | Non-paid time (break) in minutes | [optional] 
**organization_id** | **UUID** | Organization UUID (departmentId in iikoServer) | 
**role_id** | **UUID** | UUID of the role assigned to the schedule | [optional] 
**schedule_type_id** | **UUID** | Schedule type UUID | [optional] 

## Example

```python
from iikocloud_client.models.schedule_create_request import ScheduleCreateRequest

# TODO update the JSON string below
json = "{}"
# create an instance of ScheduleCreateRequest from a JSON string
schedule_create_request_instance = ScheduleCreateRequest.from_json(json)
# print the JSON string representation of the object
print(ScheduleCreateRequest.to_json())

# convert the object into a dict
schedule_create_request_dict = schedule_create_request_instance.to_dict()
# create an instance of ScheduleCreateRequest from a dict
schedule_create_request_from_dict = ScheduleCreateRequest.from_dict(schedule_create_request_dict)
```
[[Back to Model list]](../README.md#documentation-for-models) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to README]](../README.md)


