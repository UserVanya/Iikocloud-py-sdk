# Item

Item in a group.

## Properties

Name | Type | Description | Notes
------------ | ------------- | ------------- | -------------
**allergen_group_ids** | **List[str]** | Allergen group IDs. | [optional] 
**combo_id** | **str** | Combo meal ID (from the Menu.combos[] array).  REQUIRED for combo meals (itemType &#x3D; \&quot;COMBO\&quot;).  NULL for regular products. | [optional] 
**description** | **str** | Item description. | [optional] 
**is_hidden** | **bool** | Flag indicating whether the item is hidden. | [optional] 
**item_type** | **str** | Item type: \&quot;PRODUCT\&quot; (default), \&quot;COMBO\&quot;.  If not set (null), treated as PRODUCT for backward compatibility with the old menu schema. | [optional] 
**labels** | **List[str]** | List of website tags associated with the item. | [optional] 
**legal_requirements** | [**LegalRequirements**](LegalRequirements.md) | Regulatory information about the item: state registration and conformity confirmation  (certificates and declarations), returned as entered by the user.  No values are substituted: absence means \&quot;not filled in\&quot;, not \&quot;not required\&quot;.  Not returned for combo items.  Default: null. Omitted from the response when nothing is filled in. | [optional] 
**menu_item_id** | **UUID** | Unique key of the menu item. | [optional] 
**modifier_groups** | [**List[ModifierGroup]**](ModifierGroup.md) | Modifier groups. | [optional] 
**name** | **str** | Item name. | 
**okpd2_code** | **str** | OKPD2 product classification code.  Expected format: &#x60;NN&#x60;, &#x60;NN.N&#x60;, &#x60;NN.NN&#x60;, &#x60;NN.NN.N&#x60;, &#x60;NN.NN.NN&#x60; or &#x60;NN.NN.NN.NNN&#x60;, e.g. &#x60;10.85.19.000&#x60;.  No value is substituted if the code is not filled in.  Not returned for combo items.  Default: null. Omitted from the response when the code is not filled in. | [optional] 
**product_id** | **str** | Product ID.  REQUIRED for regular products. | [optional] 
**size_prices** | [**List[MenuV3SizePrice]**](MenuV3SizePrice.md) | Prices by size. | [optional] 
**sizes** | [**List[ComboSize]**](ComboSize.md) | Combo sizes with visual information (images, visibility).  Used only when itemType &#x3D; \&quot;COMBO\&quot;.  Ignored for PRODUCT (sizePrices[] is used instead).  Contains information specific to placement in a group. | [optional] 
**sort_order** | **float** | Sort order of the item in a group (starting from 0).  Optional — for explicit sorting in the UI. | [optional] 
**tags** | **List[str]** | List of internal tags associated with the item. | [optional] 

## Example

```python
from iikocloud_client.models.item import Item

# TODO update the JSON string below
json = "{}"
# create an instance of Item from a JSON string
item_instance = Item.from_json(json)
# print the JSON string representation of the object
print(Item.to_json())

# convert the object into a dict
item_dict = item_instance.to_dict()
# create an instance of Item from a dict
item_from_dict = Item.from_dict(item_dict)
```
[[Back to Model list]](../README.md#documentation-for-models) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to README]](../README.md)


