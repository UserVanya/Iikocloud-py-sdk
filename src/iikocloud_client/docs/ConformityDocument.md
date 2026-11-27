# ConformityDocument

Certificate or declaration of conformity.

## Properties

Name | Type | Description | Notes
------------ | ------------- | ------------- | -------------
**link** | **str** | Link to the document. Expected format: an &#x60;http://&#x60; or &#x60;https://&#x60; URL.  Default: null. Omitted from the response when not filled in. | [optional] 
**manufacturer** | [**Manufacturer**](Manufacturer.md) | Manufacturer stated in the document.  Default: null. Omitted from the response when not filled in. | [optional] 
**number** | **str** | Document number.  Default: null. Omitted from the response when not filled in. | [optional] 
**production_addresses** | **List[str]** | Production site addresses. Never returned as an empty array.  Default: null. Omitted from the response when no addresses. | [optional] 
**valid_from** | **str** | Start of validity. Expected format: &#x60;YYYY-MM-DD&#x60;.  Default: null. Omitted from the response when not filled in. | [optional] 
**valid_to** | **str** | End of validity. Expected format: &#x60;YYYY-MM-DD&#x60;.  Default: null. Omitted from the response when not filled in. | [optional] 

## Example

```python
from iikocloud_client.models.conformity_document import ConformityDocument

# TODO update the JSON string below
json = "{}"
# create an instance of ConformityDocument from a JSON string
conformity_document_instance = ConformityDocument.from_json(json)
# print the JSON string representation of the object
print(ConformityDocument.to_json())

# convert the object into a dict
conformity_document_dict = conformity_document_instance.to_dict()
# create an instance of ConformityDocument from a dict
conformity_document_from_dict = ConformityDocument.from_dict(conformity_document_dict)
```
[[Back to Model list]](../README.md#documentation-for-models) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to README]](../README.md)


