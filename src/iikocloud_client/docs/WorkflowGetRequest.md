# WorkflowGetRequest


## Properties

Name | Type | Description | Notes
------------ | ------------- | ------------- | -------------
**id** | **int** | Workflow ID | [optional] 

## Example

```python
from iikocloud_client.models.workflow_get_request import WorkflowGetRequest

# TODO update the JSON string below
json = "{}"
# create an instance of WorkflowGetRequest from a JSON string
workflow_get_request_instance = WorkflowGetRequest.from_json(json)
# print the JSON string representation of the object
print(WorkflowGetRequest.to_json())

# convert the object into a dict
workflow_get_request_dict = workflow_get_request_instance.to_dict()
# create an instance of WorkflowGetRequest from a dict
workflow_get_request_from_dict = WorkflowGetRequest.from_dict(workflow_get_request_dict)
```
[[Back to Model list]](../README.md#documentation-for-models) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to README]](../README.md)


