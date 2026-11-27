# Conformity

Conformity confirmation of the product.

## Properties

Name | Type | Description | Notes
------------ | ------------- | ------------- | -------------
**certificates** | [**List[ConformityDocument]**](ConformityDocument.md) | Certificates of conformity. Never returned as an empty array.  Default: null. Omitted from the response when status is neither &#x60;certification&#x60; nor  &#x60;certification_and_declaration&#x60;, or there are no certificates. | [optional] 
**declarations** | [**List[ConformityDocument]**](ConformityDocument.md) | Declarations of conformity. Never returned as an empty array.  Default: null. Omitted from the response when status is neither &#x60;declaration&#x60; nor  &#x60;certification_and_declaration&#x60;, or there are no declarations. | [optional] 
**status** | **str** | Conformity confirmation status.  Known values: &#x60;not_required&#x60;, &#x60;certification&#x60; (certificates), &#x60;declaration&#x60; (declarations),  &#x60;certification_and_declaration&#x60; (both). New values may be added.  Always present in the block. | 

## Example

```python
from iikocloud_client.models.conformity import Conformity

# TODO update the JSON string below
json = "{}"
# create an instance of Conformity from a JSON string
conformity_instance = Conformity.from_json(json)
# print the JSON string representation of the object
print(Conformity.to_json())

# convert the object into a dict
conformity_dict = conformity_instance.to_dict()
# create an instance of Conformity from a dict
conformity_from_dict = Conformity.from_dict(conformity_dict)
```
[[Back to Model list]](../README.md#documentation-for-models) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to README]](../README.md)


