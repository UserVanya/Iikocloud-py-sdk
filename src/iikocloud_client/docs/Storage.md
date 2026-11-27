# Storage


## Properties

Name | Type | Description | Notes
------------ | ------------- | ------------- | -------------
**address** | **str** | Storage address; null if the address is not filled in | [optional] 
**code** | **str** | User-defined storage code | [optional] 
**custom_transactions_allowed** | **bool** | Flag indicating whether custom transactions can be created on the associated storage account | [optional] 
**deleted** | **bool** | Flag indicating that the storage is logically deleted | [optional] 
**description** | **str** | Text description of the storage; null if the description is not filled in | [optional] 
**external_store_guid** | **str** | GUID of the supplier storage from which internal API server automatically creates an internal transfer when posting a sales act; null if the supplier storage is not configured | [optional] 
**gln** | **str** | Global Location Number (GLN) of the storage; null if the number is not set | [optional] 
**id** | **str** | Storage identifier | [optional] 
**modified_at** | **str** | Date and time of the last modification in ISO 8601 format with time zone; null if unknown | [optional] 
**name** | **str** | Display name of the storage | [optional] 
**organization_id** | **str** | Identifier of the parent storage entity in the NPE hierarchy; null if no link is set | [optional] 
**parent** | **str** | Identifier of the parent storage entity; null if no parent is set | [optional] 
**representative_supplier** | **str** | Representative supplier of the storage: outgoing invoices in its name automatically create incoming invoices for this storage; null if not configured | [optional] 
**revision** | **int** | Storage revision number | [optional] 
**system_account** | **bool** | Flag indicating that the account associated with the storage is a system account | [optional] 
**type** | **str** | Storage entity type | [optional] 

## Example

```python
from iikocloud_client.models.storage import Storage

# TODO update the JSON string below
json = "{}"
# create an instance of Storage from a JSON string
storage_instance = Storage.from_json(json)
# print the JSON string representation of the object
print(Storage.to_json())

# convert the object into a dict
storage_dict = storage_instance.to_dict()
# create an instance of Storage from a dict
storage_from_dict = Storage.from_dict(storage_dict)
```
[[Back to Model list]](../README.md#documentation-for-models) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to README]](../README.md)


