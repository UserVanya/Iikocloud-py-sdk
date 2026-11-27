# SupplierPriceListDeleteRequest


## Properties

Name | Type | Description | Notes
------------ | ------------- | ------------- | -------------
**organization_id** | **UUID** | Organization identifier (GUID). Must be in the API key scope | [optional] 
**price_list_id** | **UUID** | Identifier of the price list to delete (GUID) | [optional] 

## Example

```python
from iikocloud_client.models.supplier_price_list_delete_request import SupplierPriceListDeleteRequest

# TODO update the JSON string below
json = "{}"
# create an instance of SupplierPriceListDeleteRequest from a JSON string
supplier_price_list_delete_request_instance = SupplierPriceListDeleteRequest.from_json(json)
# print the JSON string representation of the object
print(SupplierPriceListDeleteRequest.to_json())

# convert the object into a dict
supplier_price_list_delete_request_dict = supplier_price_list_delete_request_instance.to_dict()
# create an instance of SupplierPriceListDeleteRequest from a dict
supplier_price_list_delete_request_from_dict = SupplierPriceListDeleteRequest.from_dict(supplier_price_list_delete_request_dict)
```
[[Back to Model list]](../README.md#documentation-for-models) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to README]](../README.md)


