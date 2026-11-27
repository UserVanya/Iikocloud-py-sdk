# Workflow


## Properties

Name | Type | Description | Notes
------------ | ------------- | ------------- | -------------
**account** | **int** | Identifier of the account under which the process is configured | [optional] 
**active** | **bool** | Flag indicating whether the workflow is active | [optional] 
**created_at** | **str** | Date and time when the workflow was created | [optional] 
**created_by** | **str** | User or system that created the workflow | [optional] 
**deleted** | **bool** | Flag indicating logical deletion of the workflow | [optional] 
**description** | **str** | Workflow description | [optional] 
**id** | **int** | Workflow identifier | [optional] 
**name** | **str** | Name of the workflow in the configuration | [optional] 
**order_type** | **str** | Order type | [optional] 
**settings** | **str** | Workflow settings in serialized form | [optional] 
**updated_at** | **str** | Date and time of the last workflow update | [optional] 
**updated_by** | **str** | User or system that made the last update | [optional] 
**workflow_type** | **str** | Workflow type | [optional] 

## Example

```python
from iikocloud_client.models.workflow import Workflow

# TODO update the JSON string below
json = "{}"
# create an instance of Workflow from a JSON string
workflow_instance = Workflow.from_json(json)
# print the JSON string representation of the object
print(Workflow.to_json())

# convert the object into a dict
workflow_dict = workflow_instance.to_dict()
# create an instance of Workflow from a dict
workflow_from_dict = Workflow.from_dict(workflow_dict)
```
[[Back to Model list]](../README.md#documentation-for-models) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to README]](../README.md)


