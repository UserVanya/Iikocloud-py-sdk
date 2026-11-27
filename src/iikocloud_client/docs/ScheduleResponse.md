# ScheduleResponse


## Properties

Name | Type | Description | Notes
------------ | ------------- | ------------- | -------------
**created** | **str** | Creation date and time; RMS does not return it — null | [optional] 
**date_from** | **datetime** | Schedule start. Rounded to a minute | [optional] 
**date_to** | **datetime** | Schedule end. Rounded to a minute | [optional] 
**employee_id** | **UUID** | Employee UUID | [optional] 
**employee_name** | **str** | Employee full name | [optional] 
**id** | **UUID** | Schedule UUID | [optional] 
**modified** | **str** | Last modification date and time; RMS does not return it — null | [optional] 
**non_paid_minutes** | **int** | Non-paid time (break) in minutes | [optional] 
**organization_id** | **UUID** | Organization UUID (departmentId in iikoServer) | [optional] 
**organization_name** | **str** | Organization name (departmentName in iikoServer) | [optional] 
**payment_details** | [**SchedulePaymentDetails**](SchedulePaymentDetails.md) | Payment calculation; null if not requested | [optional] 
**role_id** | **UUID** | UUID of the role assigned to the schedule | [optional] 
**role_name** | **str** | Role name | [optional] 
**schedule_type_code** | **str** | Schedule type code (e.g. DSH) | [optional] 
**schedule_type_id** | **UUID** | Schedule type UUID | [optional] 
**schedule_type_name** | **str** | Schedule type name | [optional] 

## Example

```python
from iikocloud_client.models.schedule_response import ScheduleResponse

# TODO update the JSON string below
json = "{}"
# create an instance of ScheduleResponse from a JSON string
schedule_response_instance = ScheduleResponse.from_json(json)
# print the JSON string representation of the object
print(ScheduleResponse.to_json())

# convert the object into a dict
schedule_response_dict = schedule_response_instance.to_dict()
# create an instance of ScheduleResponse from a dict
schedule_response_from_dict = ScheduleResponse.from_dict(schedule_response_dict)
```
[[Back to Model list]](../README.md#documentation-for-models) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to README]](../README.md)


