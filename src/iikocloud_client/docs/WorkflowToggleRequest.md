# WorkflowToggleRequest


## Properties

Name | Type | Description | Notes
------------ | ------------- | ------------- | -------------
**id** | **int** | Workflow ID | [optional] 

## Example

```python
from iikocloud_client.models.workflow_toggle_request import WorkflowToggleRequest

# TODO update the JSON string below
json = "{}"
# create an instance of WorkflowToggleRequest from a JSON string
workflow_toggle_request_instance = WorkflowToggleRequest.from_json(json)
# print the JSON string representation of the object
print(WorkflowToggleRequest.to_json())

# convert the object into a dict
workflow_toggle_request_dict = workflow_toggle_request_instance.to_dict()
# create an instance of WorkflowToggleRequest from a dict
workflow_toggle_request_from_dict = WorkflowToggleRequest.from_dict(workflow_toggle_request_dict)
```
[[Back to Model list]](../README.md#documentation-for-models) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to README]](../README.md)


