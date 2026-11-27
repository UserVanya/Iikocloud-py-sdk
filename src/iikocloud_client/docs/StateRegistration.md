# StateRegistration

State registration of the product.

## Properties

Name | Type | Description | Notes
------------ | ------------- | ------------- | -------------
**certificate_link** | **str** | Link to the state registration certificate. Expected format: an &#x60;http://&#x60; or &#x60;https://&#x60; URL.  Default: null. Omitted from the response when status is not &#x60;required&#x60;. | [optional] 
**certificate_number** | **str** | State registration certificate number.  Default: null. Omitted from the response when status is not &#x60;required&#x60;. | [optional] 
**product_name** | **str** | Product name as stated in the certificate.  Default: null. Omitted from the response when not filled in (optional even when status is &#x60;required&#x60;). | [optional] 
**registration_date** | **str** | Registration date. Expected format: &#x60;YYYY-MM-DD&#x60;.  Default: null. Omitted from the response when status is not &#x60;required&#x60;. | [optional] 
**status** | **str** | State registration status.  Known values: &#x60;required&#x60; means the product is subject to state registration and registration  details are provided; &#x60;not_required&#x60; means it is not. New values may be added.  Always present in the block. | 

## Example

```python
from iikocloud_client.models.state_registration import StateRegistration

# TODO update the JSON string below
json = "{}"
# create an instance of StateRegistration from a JSON string
state_registration_instance = StateRegistration.from_json(json)
# print the JSON string representation of the object
print(StateRegistration.to_json())

# convert the object into a dict
state_registration_dict = state_registration_instance.to_dict()
# create an instance of StateRegistration from a dict
state_registration_from_dict = StateRegistration.from_dict(state_registration_dict)
```
[[Back to Model list]](../README.md#documentation-for-models) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to README]](../README.md)


