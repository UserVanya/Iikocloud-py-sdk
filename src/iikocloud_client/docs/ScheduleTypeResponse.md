# ScheduleTypeResponse


## Properties

Name | Type | Description | Notes
------------ | ------------- | ------------- | -------------
**code** | **str** | Schedule type code (e.g. DSH) | [optional] 
**comment** | **str** | Comment | [optional] 
**id** | **UUID** | Schedule type UUID | [optional] 
**length_minutes** | **int** | Schedule length in minutes | [optional] 
**name** | **str** | Schedule type name | [optional] 
**organization_id** | **UUID** | Organization UUID; RMS does not return it for schedule types — null | [optional] 
**overtime** | **bool** | Overtime flag | [optional] 
**revision** | **int** | Revision; RMS does not return it — null | [optional] 
**start_time** | **str** | Schedule start time (HH:mm) | [optional] 
**tariff** | **float** | Hourly rate (tariff) | [optional] 

## Example

```python
from iikocloud_client.models.schedule_type_response import ScheduleTypeResponse

# TODO update the JSON string below
json = "{}"
# create an instance of ScheduleTypeResponse from a JSON string
schedule_type_response_instance = ScheduleTypeResponse.from_json(json)
# print the JSON string representation of the object
print(ScheduleTypeResponse.to_json())

# convert the object into a dict
schedule_type_response_dict = schedule_type_response_instance.to_dict()
# create an instance of ScheduleTypeResponse from a dict
schedule_type_response_from_dict = ScheduleTypeResponse.from_dict(schedule_type_response_dict)
```
[[Back to Model list]](../README.md#documentation-for-models) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to README]](../README.md)


