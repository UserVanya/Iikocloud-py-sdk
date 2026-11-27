# WorkflowListRequest


## Properties

Name | Type | Description | Notes
------------ | ------------- | ------------- | -------------
**limit** | **int** | Number of items | [optional] 
**offset** | **int** | Offset in the request (for pagination) | [optional] 

## Example

```python
from iikocloud_client.models.workflow_list_request import WorkflowListRequest

# TODO update the JSON string below
json = "{}"
# create an instance of WorkflowListRequest from a JSON string
workflow_list_request_instance = WorkflowListRequest.from_json(json)
# print the JSON string representation of the object
print(WorkflowListRequest.to_json())

# convert the object into a dict
workflow_list_request_dict = workflow_list_request_instance.to_dict()
# create an instance of WorkflowListRequest from a dict
workflow_list_request_from_dict = WorkflowListRequest.from_dict(workflow_list_request_dict)
```
[[Back to Model list]](../README.md#documentation-for-models) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to README]](../README.md)


