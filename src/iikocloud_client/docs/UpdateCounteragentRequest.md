# UpdateCounteragentRequest


## Properties

Name | Type | Description | Notes
------------ | ------------- | ------------- | -------------
**actual_address** | **str** | Actual address, up to 500 characters | [optional] 
**address** | **str** | Address | [optional] 
**bank** | **str** | Bank name | [optional] 
**bank_city** | **str** | Bank city | [optional] 
**bik** | **str** | BIK | [optional] 
**cell_phone** | **str** | Mobile phone | [optional] 
**client** | **bool** | Guest flag. When omitted the current value is kept (false on creation) | [optional] 
**code** | **str** | Counteragent code, unique within the organization | 
**company** | **str** | Full legal name of the organization | [optional] 
**correspondent_account** | **str** | Correspondent account | [optional] 
**counteragent_id** | **UUID** | Counteragent whose details are updated. Counteragent list: /api/inventory/v1/counteragents/list | 
**department_codes** | **List[UUID]** | Departments the counteragent belongs to. Department list: /api/inventory/v1/organizations/tree | [optional] 
**email** | **str** | Email address | [optional] 
**employee** | **bool** | Employee flag. When omitted the current value is kept (false on creation) | [optional] 
**first_name** | **str** | First name | [optional] 
**gln** | **str** | GLN / EGAIS identifier | [optional] 
**iban** | **str** | IBAN | [optional] 
**inn** | **str** | Deprecated, use taxpayerIdNumber (taxpayer ID number: digits only) | [optional] 
**kpp** | **str** | Tax registration reason code: 9 digits | [optional] 
**last_name** | **str** | Last name | [optional] 
**legal_address** | **str** | Legal address, up to 500 characters | [optional] 
**middle_name** | **str** | Middle name | [optional] 
**name** | **str** | System name — the working title employees use to find the counteragent | 
**note** | **str** | Note | [optional] 
**okdp** | **str** | OKDP | [optional] 
**okpo** | **str** | OKPO | [optional] 
**organization_id** | **UUID** | Organization identifier (GUID) | 
**phone** | **str** | Phone | [optional] 
**preferred_department_code** | **UUID** | Department the counteragent is assigned to. Department list: /api/inventory/v1/organizations/tree | [optional] 
**registration_number** | **str** | Registration number | [optional] 
**responsible_for_department_codes** | **List[UUID]** | Departments the counteragent is responsible for. Department list: /api/inventory/v1/organizations/tree | [optional] 
**settlement_account** | **str** | Settlement account | [optional] 
**snils** | **str** | SNILS | [optional] 
**supplier** | **bool** | Supplier flag. When omitted the current value is kept (false on creation) | [optional] 
**supplier_type** | **str** | Supplier type (SUPPLIER, IMPORTER, PRODUCER) | [optional] 
**swift_bic** | **str** | SWIFT BIC | [optional] 
**taxpayer_id_number** | **str** | Taxpayer ID number: digits only | [optional] 

## Example

```python
from iikocloud_client.models.update_counteragent_request import UpdateCounteragentRequest

# TODO update the JSON string below
json = "{}"
# create an instance of UpdateCounteragentRequest from a JSON string
update_counteragent_request_instance = UpdateCounteragentRequest.from_json(json)
# print the JSON string representation of the object
print(UpdateCounteragentRequest.to_json())

# convert the object into a dict
update_counteragent_request_dict = update_counteragent_request_instance.to_dict()
# create an instance of UpdateCounteragentRequest from a dict
update_counteragent_request_from_dict = UpdateCounteragentRequest.from_dict(update_counteragent_request_dict)
```
[[Back to Model list]](../README.md#documentation-for-models) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to README]](../README.md)


