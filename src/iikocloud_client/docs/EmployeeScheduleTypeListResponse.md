# EmployeeScheduleTypeListResponse


## Properties

Name | Type | Description | Notes
------------ | ------------- | ------------- | -------------
**items** | [**List[ScheduleTypeResponse]**](ScheduleTypeResponse.md) | Schedule types | [optional] 
**limit** | **int** | Maximum number of records in the response (1..1000) | [optional] 
**offset** | **int** | Number of records to skip from the beginning | [optional] 
**total_count** | **int** | Total number of records matching the selected filter rules | [optional] 

## Example

```python
from iikocloud_client.models.employee_schedule_type_list_response import EmployeeScheduleTypeListResponse

# TODO update the JSON string below
json = "{}"
# create an instance of EmployeeScheduleTypeListResponse from a JSON string
employee_schedule_type_list_response_instance = EmployeeScheduleTypeListResponse.from_json(json)
# print the JSON string representation of the object
print(EmployeeScheduleTypeListResponse.to_json())

# convert the object into a dict
employee_schedule_type_list_response_dict = employee_schedule_type_list_response_instance.to_dict()
# create an instance of EmployeeScheduleTypeListResponse from a dict
employee_schedule_type_list_response_from_dict = EmployeeScheduleTypeListResponse.from_dict(employee_schedule_type_list_response_dict)
```
[[Back to Model list]](../README.md#documentation-for-models) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to README]](../README.md)


