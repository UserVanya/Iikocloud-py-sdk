# SaveCounteragentResponse


## Properties

Name | Type | Description | Notes
------------ | ------------- | ------------- | -------------
**counteragent_id** | **UUID** | Identifier of the saved counteragent. The card is available via /api/inventory/v1/counteragents/get | [optional] 

## Example

```python
from iikocloud_client.models.save_counteragent_response import SaveCounteragentResponse

# TODO update the JSON string below
json = "{}"
# create an instance of SaveCounteragentResponse from a JSON string
save_counteragent_response_instance = SaveCounteragentResponse.from_json(json)
# print the JSON string representation of the object
print(SaveCounteragentResponse.to_json())

# convert the object into a dict
save_counteragent_response_dict = save_counteragent_response_instance.to_dict()
# create an instance of SaveCounteragentResponse from a dict
save_counteragent_response_from_dict = SaveCounteragentResponse.from_dict(save_counteragent_response_dict)
```
[[Back to Model list]](../README.md#documentation-for-models) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to README]](../README.md)


