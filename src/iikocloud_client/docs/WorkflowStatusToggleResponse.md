# WorkflowStatusToggleResponse


## Properties

Name | Type | Description | Notes
------------ | ------------- | ------------- | -------------
**active** | **bool** | Flag indicating whether the workflow is active | [optional] 
**id** | **int** | Workflow ID | [optional] 

## Example

```python
from iikocloud_client.models.workflow_status_toggle_response import WorkflowStatusToggleResponse

# TODO update the JSON string below
json = "{}"
# create an instance of WorkflowStatusToggleResponse from a JSON string
workflow_status_toggle_response_instance = WorkflowStatusToggleResponse.from_json(json)
# print the JSON string representation of the object
print(WorkflowStatusToggleResponse.to_json())

# convert the object into a dict
workflow_status_toggle_response_dict = workflow_status_toggle_response_instance.to_dict()
# create an instance of WorkflowStatusToggleResponse from a dict
workflow_status_toggle_response_from_dict = WorkflowStatusToggleResponse.from_dict(workflow_status_toggle_response_dict)
```
[[Back to Model list]](../README.md#documentation-for-models) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to README]](../README.md)


