# OrderUnitsSelectUnit


## Properties

Name | Type | Description | Notes
------------ | ------------- | ------------- | -------------
**container_id** | **str** | Container (packing unit) identifier | [optional] 
**product_id** | **str** | Product identifier | [optional] 
**quantity** | **int** | Quantity in selected container | [optional] 

## Example

```python
from iikocloud_client.models.order_units_select_unit import OrderUnitsSelectUnit

# TODO update the JSON string below
json = "{}"
# create an instance of OrderUnitsSelectUnit from a JSON string
order_units_select_unit_instance = OrderUnitsSelectUnit.from_json(json)
# print the JSON string representation of the object
print(OrderUnitsSelectUnit.to_json())

# convert the object into a dict
order_units_select_unit_dict = order_units_select_unit_instance.to_dict()
# create an instance of OrderUnitsSelectUnit from a dict
order_units_select_unit_from_dict = OrderUnitsSelectUnit.from_dict(order_units_select_unit_dict)
```
[[Back to Model list]](../README.md#documentation-for-models) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to README]](../README.md)


