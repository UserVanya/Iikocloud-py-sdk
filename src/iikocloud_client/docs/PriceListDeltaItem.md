# PriceListDeltaItem


## Properties

Name | Type | Description | Notes
------------ | ------------- | ------------- | -------------
**date_from** | **datetime** | Price start (start of the business day) | [optional] 
**date_to** | **datetime** | Price end (start of the business day, exclusive). null — indefinite | [optional] 
**price** | **float** | Sales price | [optional] 
**product_id** | **UUID** | Product identifier (GUID) | [optional] 
**product_name** | **str** | Product name. Filled only when returnFullDetails &#x3D; true | [optional] 
**product_size_id** | **UUID** | Product size identifier (GUID). null — the price is set for the whole product | [optional] 
**revision** | **int** | Export revision the item was received in | [optional] 
**schedule_id** | **UUID** | Price schedule identifier (GUID). null — the base price list without a schedule | [optional] 
**store_id** | **UUID** | Store identifier (GUID) | [optional] 
**store_name** | **str** | Store name. Filled only when returnFullDetails &#x3D; true | [optional] 

## Example

```python
from iikocloud_client.models.price_list_delta_item import PriceListDeltaItem

# TODO update the JSON string below
json = "{}"
# create an instance of PriceListDeltaItem from a JSON string
price_list_delta_item_instance = PriceListDeltaItem.from_json(json)
# print the JSON string representation of the object
print(PriceListDeltaItem.to_json())

# convert the object into a dict
price_list_delta_item_dict = price_list_delta_item_instance.to_dict()
# create an instance of PriceListDeltaItem from a dict
price_list_delta_item_from_dict = PriceListDeltaItem.from_dict(price_list_delta_item_dict)
```
[[Back to Model list]](../README.md#documentation-for-models) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to README]](../README.md)


