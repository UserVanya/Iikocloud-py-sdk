# AvailabilityListRequest


## Properties

Name | Type | Description | Notes
------------ | ------------- | ------------- | -------------
**date_from** | **datetime** | Period start — inclusive boundary | 
**date_to** | **datetime** | Period end — exclusive boundary | 
**department_ids** | **List[UUID]** | Non-empty unique array of department UUIDs to filter by | [optional] 
**employee_ids** | **List[UUID]** | Non-empty unique array of employee UUIDs to filter by | [optional] 
**organization_id** | **UUID** | Organization UUID | 
**role_ids** | **List[UUID]** | Non-empty unique array of role UUIDs to filter by | [optional] 

## Example

```python
from iikocloud_client.models.availability_list_request import AvailabilityListRequest

# TODO update the JSON string below
json = "{}"
# create an instance of AvailabilityListRequest from a JSON string
availability_list_request_instance = AvailabilityListRequest.from_json(json)
# print the JSON string representation of the object
print(AvailabilityListRequest.to_json())

# convert the object into a dict
availability_list_request_dict = availability_list_request_instance.to_dict()
# create an instance of AvailabilityListRequest from a dict
availability_list_request_from_dict = AvailabilityListRequest.from_dict(availability_list_request_dict)
```
[[Back to Model list]](../README.md#documentation-for-models) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to README]](../README.md)


