# ScheduleListRequest


## Properties

Name | Type | Description | Notes
------------ | ------------- | ------------- | -------------
**date_from** | **date** | Period start date (inclusive). YYYY-MM-DD | 
**date_to** | **date** | Period end date (INCLUSIVE). YYYY-MM-DD | 
**employee_ids** | **List[UUID]** | Non-empty unique array of employee UUIDs to filter by | [optional] 
**limit** | **int** | Maximum number of records in the response (1..1000) | [optional] 
**offset** | **int** | Number of records to skip from the beginning | [optional] 
**organization_ids** | **List[UUID]** | Non-empty unique array of organization UUIDs to filter by. If omitted — all organizations from the API key scope | [optional] 
**with_payment_details** | **bool** | true — adds paymentDetails. If there are unclosed attendances that started before the period, 409 is returned | [optional] 

## Example

```python
from iikocloud_client.models.schedule_list_request import ScheduleListRequest

# TODO update the JSON string below
json = "{}"
# create an instance of ScheduleListRequest from a JSON string
schedule_list_request_instance = ScheduleListRequest.from_json(json)
# print the JSON string representation of the object
print(ScheduleListRequest.to_json())

# convert the object into a dict
schedule_list_request_dict = schedule_list_request_instance.to_dict()
# create an instance of ScheduleListRequest from a dict
schedule_list_request_from_dict = ScheduleListRequest.from_dict(schedule_list_request_dict)
```
[[Back to Model list]](../README.md#documentation-for-models) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to README]](../README.md)


