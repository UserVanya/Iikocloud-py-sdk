# AvailabilityItem


## Properties

Name | Type | Description | Notes
------------ | ------------- | ------------- | -------------
**date_from** | **datetime** | Period start — inclusive boundary | [optional] 
**date_to** | **datetime** | Period end — exclusive boundary | [optional] 
**employee_id** | **UUID** | Employee UUID | [optional] 
**employee_name** | **str** | Employee full name | [optional] 
**role_name** | **str** | Employee&#39;s main role name | [optional] 

## Example

```python
from iikocloud_client.models.availability_item import AvailabilityItem

# TODO update the JSON string below
json = "{}"
# create an instance of AvailabilityItem from a JSON string
availability_item_instance = AvailabilityItem.from_json(json)
# print the JSON string representation of the object
print(AvailabilityItem.to_json())

# convert the object into a dict
availability_item_dict = availability_item_instance.to_dict()
# create an instance of AvailabilityItem from a dict
availability_item_from_dict = AvailabilityItem.from_dict(availability_item_dict)
```
[[Back to Model list]](../README.md#documentation-for-models) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to README]](../README.md)


