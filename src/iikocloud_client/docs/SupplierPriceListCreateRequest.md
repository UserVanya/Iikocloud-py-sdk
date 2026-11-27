# SupplierPriceListCreateRequest


## Properties

Name | Type | Description | Notes
------------ | ------------- | ------------- | -------------
**counteragent_id** | **UUID** | Supplier identifier (GUID). The counterparty must be a supplier | [optional] 
**date_from** | **date** | Price list start date (YYYY-MM-DD) | [optional] 
**date_to** | **date** | Price list end date (YYYY-MM-DD). Omitted — until the next price list starts | [optional] 
**delete_with_same_date** | **bool** | Delete the existing supplier price list with the same start date. Default false | [optional] 
**items** | [**List[SupplierPriceListItemRequest]**](SupplierPriceListItemRequest.md) | Price list items. At least one | [optional] 
**organization_id** | **UUID** | Organization identifier (GUID). Must be in the API key scope | [optional] 
**save_with_errors** | **bool** | Save the price list even if validation fails (messages are returned in messages). Default false — a validation error returns 400 | [optional] 

## Example

```python
from iikocloud_client.models.supplier_price_list_create_request import SupplierPriceListCreateRequest

# TODO update the JSON string below
json = "{}"
# create an instance of SupplierPriceListCreateRequest from a JSON string
supplier_price_list_create_request_instance = SupplierPriceListCreateRequest.from_json(json)
# print the JSON string representation of the object
print(SupplierPriceListCreateRequest.to_json())

# convert the object into a dict
supplier_price_list_create_request_dict = supplier_price_list_create_request_instance.to_dict()
# create an instance of SupplierPriceListCreateRequest from a dict
supplier_price_list_create_request_from_dict = SupplierPriceListCreateRequest.from_dict(supplier_price_list_create_request_dict)
```
[[Back to Model list]](../README.md#documentation-for-models) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to README]](../README.md)


