# ShortWorkflow


## Properties

Name | Type | Description | Notes
------------ | ------------- | ------------- | -------------
**id** | **int** | Workflow identifier | [optional] 
**name** | **str** | Short name of the workflow | [optional] 

## Example

```python
from iikocloud_client.models.short_workflow import ShortWorkflow

# TODO update the JSON string below
json = "{}"
# create an instance of ShortWorkflow from a JSON string
short_workflow_instance = ShortWorkflow.from_json(json)
# print the JSON string representation of the object
print(ShortWorkflow.to_json())

# convert the object into a dict
short_workflow_dict = short_workflow_instance.to_dict()
# create an instance of ShortWorkflow from a dict
short_workflow_from_dict = ShortWorkflow.from_dict(short_workflow_dict)
```
[[Back to Model list]](../README.md#documentation-for-models) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to README]](../README.md)


