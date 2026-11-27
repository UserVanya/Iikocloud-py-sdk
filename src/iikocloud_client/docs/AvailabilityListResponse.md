# AvailabilityListResponse


## Properties

Name | Type | Description | Notes
------------ | ------------- | ------------- | -------------
**items** | [**List[AvailabilityItem]**](AvailabilityItem.md) | Free-time segments | [optional] 
**total_count** | **int** | Total number of records matching the selected filter rules | [optional] 

## Example

```python
from iikocloud_client.models.availability_list_response import AvailabilityListResponse

# TODO update the JSON string below
json = "{}"
# create an instance of AvailabilityListResponse from a JSON string
availability_list_response_instance = AvailabilityListResponse.from_json(json)
# print the JSON string representation of the object
print(AvailabilityListResponse.to_json())

# convert the object into a dict
availability_list_response_dict = availability_list_response_instance.to_dict()
# create an instance of AvailabilityListResponse from a dict
availability_list_response_from_dict = AvailabilityListResponse.from_dict(availability_list_response_dict)
```
[[Back to Model list]](../README.md#documentation-for-models) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to README]](../README.md)


