# EmployeeScheduleTypeListRequest


## Properties

Name | Type | Description | Notes
------------ | ------------- | ------------- | -------------
**limit** | **int** | Maximum number of records in the response (1..1000) | [optional] 
**offset** | **int** | Number of records to skip from the beginning | [optional] 
**organization_ids** | **List[UUID]** | Non-empty unique array of organization UUIDs to filter by. If omitted — all organizations from the API key scope | [optional] 

## Example

```python
from iikocloud_client.models.employee_schedule_type_list_request import EmployeeScheduleTypeListRequest

# TODO update the JSON string below
json = "{}"
# create an instance of EmployeeScheduleTypeListRequest from a JSON string
employee_schedule_type_list_request_instance = EmployeeScheduleTypeListRequest.from_json(json)
# print the JSON string representation of the object
print(EmployeeScheduleTypeListRequest.to_json())

# convert the object into a dict
employee_schedule_type_list_request_dict = employee_schedule_type_list_request_instance.to_dict()
# create an instance of EmployeeScheduleTypeListRequest from a dict
employee_schedule_type_list_request_from_dict = EmployeeScheduleTypeListRequest.from_dict(employee_schedule_type_list_request_dict)
```
[[Back to Model list]](../README.md#documentation-for-models) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to README]](../README.md)


