# FilterConditionV1


## Properties

Name | Type | Description | Notes
------------ | ------------- | ------------- | -------------
**var_field** | **str** | Field name for filtering | [optional] 
**op** | **str** | Operation (\&quot;eq\&quot;, \&quot;ne\&quot;, \&quot;gt\&quot;, \&quot;gte\&quot;, \&quot;lt\&quot;, \&quot;lte\&quot;, \&quot;in\&quot;, \&quot;nin\&quot;, \&quot;like\&quot;, \&quot;blank\&quot;, \&quot;notblank\&quot;) | [optional] 
**value** | **object** | Value for filtering by the field | [optional] 

## Example

```python
from iikocloud_client.models.filter_condition_v1 import FilterConditionV1

# TODO update the JSON string below
json = "{}"
# create an instance of FilterConditionV1 from a JSON string
filter_condition_v1_instance = FilterConditionV1.from_json(json)
# print the JSON string representation of the object
print(FilterConditionV1.to_json())

# convert the object into a dict
filter_condition_v1_dict = filter_condition_v1_instance.to_dict()
# create an instance of FilterConditionV1 from a dict
filter_condition_v1_from_dict = FilterConditionV1.from_dict(filter_condition_v1_dict)
```
[[Back to Model list]](../README.md#documentation-for-models) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to README]](../README.md)


