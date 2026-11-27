# PayInOutType


## Properties

Name | Type | Description | Notes
------------ | ------------- | ------------- | -------------
**code** | **str** | Code of the directory entry | [optional] 
**id** | **UUID** | UUID of the directory entry | [optional] 
**is_deleted** | **bool** | Whether the directory entry is deleted | [optional] 
**name** | **str** | Name of the directory entry | [optional] 

## Example

```python
from iikocloud_client.models.pay_in_out_type import PayInOutType

# TODO update the JSON string below
json = "{}"
# create an instance of PayInOutType from a JSON string
pay_in_out_type_instance = PayInOutType.from_json(json)
# print the JSON string representation of the object
print(PayInOutType.to_json())

# convert the object into a dict
pay_in_out_type_dict = pay_in_out_type_instance.to_dict()
# create an instance of PayInOutType from a dict
pay_in_out_type_from_dict = PayInOutType.from_dict(pay_in_out_type_dict)
```
[[Back to Model list]](../README.md#documentation-for-models) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to README]](../README.md)


