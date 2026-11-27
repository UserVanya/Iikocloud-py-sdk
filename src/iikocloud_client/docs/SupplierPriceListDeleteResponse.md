# SupplierPriceListDeleteResponse


## Properties

Name | Type | Description | Notes
------------ | ------------- | ------------- | -------------
**price_list_id** | **UUID** | Deleted price list identifier (GUID) | [optional] 

## Example

```python
from iikocloud_client.models.supplier_price_list_delete_response import SupplierPriceListDeleteResponse

# TODO update the JSON string below
json = "{}"
# create an instance of SupplierPriceListDeleteResponse from a JSON string
supplier_price_list_delete_response_instance = SupplierPriceListDeleteResponse.from_json(json)
# print the JSON string representation of the object
print(SupplierPriceListDeleteResponse.to_json())

# convert the object into a dict
supplier_price_list_delete_response_dict = supplier_price_list_delete_response_instance.to_dict()
# create an instance of SupplierPriceListDeleteResponse from a dict
supplier_price_list_delete_response_from_dict = SupplierPriceListDeleteResponse.from_dict(supplier_price_list_delete_response_dict)
```
[[Back to Model list]](../README.md#documentation-for-models) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to README]](../README.md)


