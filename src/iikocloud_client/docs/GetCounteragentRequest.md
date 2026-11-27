# GetCounteragentRequest


## Properties

Name | Type | Description | Notes
------------ | ------------- | ------------- | -------------
**counteragent_id** | **UUID** | Counteragent whose card is requested. Counteragent list: /api/inventory/v1/counteragents/list | 
**organization_id** | **UUID** | Organization identifier (GUID) | 

## Example

```python
from iikocloud_client.models.get_counteragent_request import GetCounteragentRequest

# TODO update the JSON string below
json = "{}"
# create an instance of GetCounteragentRequest from a JSON string
get_counteragent_request_instance = GetCounteragentRequest.from_json(json)
# print the JSON string representation of the object
print(GetCounteragentRequest.to_json())

# convert the object into a dict
get_counteragent_request_dict = get_counteragent_request_instance.to_dict()
# create an instance of GetCounteragentRequest from a dict
get_counteragent_request_from_dict = GetCounteragentRequest.from_dict(get_counteragent_request_dict)
```
[[Back to Model list]](../README.md#documentation-for-models) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to README]](../README.md)


