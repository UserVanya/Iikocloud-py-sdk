# ScheduleListResponse


## Properties

Name | Type | Description | Notes
------------ | ------------- | ------------- | -------------
**items** | [**List[ScheduleResponse]**](ScheduleResponse.md) | Schedules | [optional] 
**limit** | **int** | Maximum number of records in the response (1..1000) | [optional] 
**offset** | **int** | Number of records to skip from the beginning | [optional] 
**total_count** | **int** | Total number of records matching the selected filter rules | [optional] 

## Example

```python
from iikocloud_client.models.schedule_list_response import ScheduleListResponse

# TODO update the JSON string below
json = "{}"
# create an instance of ScheduleListResponse from a JSON string
schedule_list_response_instance = ScheduleListResponse.from_json(json)
# print the JSON string representation of the object
print(ScheduleListResponse.to_json())

# convert the object into a dict
schedule_list_response_dict = schedule_list_response_instance.to_dict()
# create an instance of ScheduleListResponse from a dict
schedule_list_response_from_dict = ScheduleListResponse.from_dict(schedule_list_response_dict)
```
[[Back to Model list]](../README.md#documentation-for-models) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to README]](../README.md)


