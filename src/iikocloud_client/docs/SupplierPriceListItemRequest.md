# SupplierPriceListItemRequest


## Properties

Name | Type | Description | Notes
------------ | ------------- | ------------- | -------------
**allowable_price_deviation** | **float** | Allowed price deviation, %. Default 10 | [optional] 
**container_id** | **UUID** | Container identifier of our product (GUID). 00000000-0000-0000-0000-000000000000 — no container | [optional] 
**native_product_id** | **UUID** | Our product identifier (GUID) | [optional] 
**price** | **float** | Purchase price | [optional] 
**supplier_product_id** | **UUID** | Supplier product identifier (GUID). The supplier product must already exist in the nomenclature | [optional] 

## Example

```python
from iikocloud_client.models.supplier_price_list_item_request import SupplierPriceListItemRequest

# TODO update the JSON string below
json = "{}"
# create an instance of SupplierPriceListItemRequest from a JSON string
supplier_price_list_item_request_instance = SupplierPriceListItemRequest.from_json(json)
# print the JSON string representation of the object
print(SupplierPriceListItemRequest.to_json())

# convert the object into a dict
supplier_price_list_item_request_dict = supplier_price_list_item_request_instance.to_dict()
# create an instance of SupplierPriceListItemRequest from a dict
supplier_price_list_item_request_from_dict = SupplierPriceListItemRequest.from_dict(supplier_price_list_item_request_dict)
```
[[Back to Model list]](../README.md#documentation-for-models) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to README]](../README.md)


