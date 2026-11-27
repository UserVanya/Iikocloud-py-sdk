# SupplierPriceListUpdateRequest


## Properties

Name | Type | Description | Notes
------------ | ------------- | ------------- | -------------
**counteragent_id** | **UUID** | Supplier identifier (GUID) the price list belongs to | [optional] 
**date_from** | **date** | Price list start date (YYYY-MM-DD). Must match the start date of the price list being updated | [optional] 
**date_to** | **date** | Price list end date (YYYY-MM-DD). Omitted — until the next price list starts | [optional] 
**items** | [**List[SupplierPriceListItemRequest]**](SupplierPriceListItemRequest.md) | New price list items. Replaces the current items. At least one | [optional] 
**organization_id** | **UUID** | Organization identifier (GUID). Must be in the API key scope | [optional] 
**price_list_id** | **UUID** | Price list identifier (GUID) from counteragents/pricelist/list | [optional] 
**save_with_errors** | **bool** | Save the price list even if validation fails. Default false | [optional] 

## Example

```python
from iikocloud_client.models.supplier_price_list_update_request import SupplierPriceListUpdateRequest

# TODO update the JSON string below
json = "{}"
# create an instance of SupplierPriceListUpdateRequest from a JSON string
supplier_price_list_update_request_instance = SupplierPriceListUpdateRequest.from_json(json)
# print the JSON string representation of the object
print(SupplierPriceListUpdateRequest.to_json())

# convert the object into a dict
supplier_price_list_update_request_dict = supplier_price_list_update_request_instance.to_dict()
# create an instance of SupplierPriceListUpdateRequest from a dict
supplier_price_list_update_request_from_dict = SupplierPriceListUpdateRequest.from_dict(supplier_price_list_update_request_dict)
```
[[Back to Model list]](../README.md#documentation-for-models) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to README]](../README.md)


