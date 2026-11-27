# SupplierPriceListSaveResponse


## Properties

Name | Type | Description | Notes
------------ | ------------- | ------------- | -------------
**messages** | **List[str]** | Validation messages | [optional] 
**price_list_id** | **UUID** | Saved price list identifier (GUID) | [optional] 

## Example

```python
from iikocloud_client.models.supplier_price_list_save_response import SupplierPriceListSaveResponse

# TODO update the JSON string below
json = "{}"
# create an instance of SupplierPriceListSaveResponse from a JSON string
supplier_price_list_save_response_instance = SupplierPriceListSaveResponse.from_json(json)
# print the JSON string representation of the object
print(SupplierPriceListSaveResponse.to_json())

# convert the object into a dict
supplier_price_list_save_response_dict = supplier_price_list_save_response_instance.to_dict()
# create an instance of SupplierPriceListSaveResponse from a dict
supplier_price_list_save_response_from_dict = SupplierPriceListSaveResponse.from_dict(supplier_price_list_save_response_dict)
```
[[Back to Model list]](../README.md#documentation-for-models) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to README]](../README.md)


