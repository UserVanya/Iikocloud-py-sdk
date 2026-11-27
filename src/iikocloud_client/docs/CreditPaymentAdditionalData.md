# CreditPaymentAdditionalData


## Properties

Name | Type | Description | Notes
------------ | ------------- | ------------- | -------------
**counteragent_id** | **UUID** | Counteragent ID.   &gt; Allowed from version &#x60;9.2.6&#x60;. | 

## Example

```python
from iikocloud_client.models.credit_payment_additional_data import CreditPaymentAdditionalData

# TODO update the JSON string below
json = "{}"
# create an instance of CreditPaymentAdditionalData from a JSON string
credit_payment_additional_data_instance = CreditPaymentAdditionalData.from_json(json)
# print the JSON string representation of the object
print(CreditPaymentAdditionalData.to_json())

# convert the object into a dict
credit_payment_additional_data_dict = credit_payment_additional_data_instance.to_dict()
# create an instance of CreditPaymentAdditionalData from a dict
credit_payment_additional_data_from_dict = CreditPaymentAdditionalData.from_dict(credit_payment_additional_data_dict)
```
[[Back to Model list]](../README.md#documentation-for-models) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to README]](../README.md)


