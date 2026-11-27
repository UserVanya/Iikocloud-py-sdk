# LegalRequirements

Regulatory information about the item.

## Properties

Name | Type | Description | Notes
------------ | ------------- | ------------- | -------------
**conformity** | [**Conformity**](Conformity.md) | Conformity confirmation of the product.  Default: null. Omitted from the response when not specified. | [optional] 
**state_registration** | [**StateRegistration**](StateRegistration.md) | State registration of the product.  Default: null. Omitted from the response when not specified. | [optional] 

## Example

```python
from iikocloud_client.models.legal_requirements import LegalRequirements

# TODO update the JSON string below
json = "{}"
# create an instance of LegalRequirements from a JSON string
legal_requirements_instance = LegalRequirements.from_json(json)
# print the JSON string representation of the object
print(LegalRequirements.to_json())

# convert the object into a dict
legal_requirements_dict = legal_requirements_instance.to_dict()
# create an instance of LegalRequirements from a dict
legal_requirements_from_dict = LegalRequirements.from_dict(legal_requirements_dict)
```
[[Back to Model list]](../README.md#documentation-for-models) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to README]](../README.md)


