# CreditPayment

Credit payment (cashless payment charged to a counteragent).  Supported for delivery orders only.

## Properties

Name | Type | Description | Notes
------------ | ------------- | ------------- | -------------

## Example

```python
from iikocloud_client.models.credit_payment import CreditPayment

# TODO update the JSON string below
json = "{}"
# create an instance of CreditPayment from a JSON string
credit_payment_instance = CreditPayment.from_json(json)
# print the JSON string representation of the object
print(CreditPayment.to_json())

# convert the object into a dict
credit_payment_dict = credit_payment_instance.to_dict()
# create an instance of CreditPayment from a dict
credit_payment_from_dict = CreditPayment.from_dict(credit_payment_dict)
```
[[Back to Model list]](../README.md#documentation-for-models) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to README]](../README.md)


