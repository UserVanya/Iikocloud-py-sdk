# OrganizationV2


## Properties

Name | Type | Description | Notes
------------ | ------------- | ------------- | -------------
**children** | [**List[OrganizationV2]**](OrganizationV2.md) | Child organizations with the same recursive structure; an empty array is returned for a leaf node | [optional] 
**code** | **str** | User-defined organization code; null if the code is not set | [optional] 
**crm_id** | **int** | Numeric organization identifier in CRM; null if it is not set | [optional] 
**iiko_uid** | **str** | Organization identifier in RMS; null if it is not set | [optional] 
**is_cloud** | **bool** | Flag indicating that the organization runs on cloud infrastructure | [optional] 
**name** | **str** | Display name of the organization; null if the name is not provided by the source | [optional] 
**organization_id** | **str** | UOC organization identifier | [optional] 
**parent_id** | **str** | UOC identifier of the parent organization; null for the root node | [optional] 
**type** | **str** | Organization node type. Confirmed values: DEPARTMENT — department, STORE — store, CENTRALSTORE — central store, CENTRALOFFICE — central office, MANUFACTURE — production, SALEPOINT — point of sale | [optional] 
**version** | **str** | internal API server version of the organization; null if the version is unknown | [optional] 

## Example

```python
from iikocloud_client.models.organization_v2 import OrganizationV2

# TODO update the JSON string below
json = "{}"
# create an instance of OrganizationV2 from a JSON string
organization_v2_instance = OrganizationV2.from_json(json)
# print the JSON string representation of the object
print(OrganizationV2.to_json())

# convert the object into a dict
organization_v2_dict = organization_v2_instance.to_dict()
# create an instance of OrganizationV2 from a dict
organization_v2_from_dict = OrganizationV2.from_dict(organization_v2_dict)
```
[[Back to Model list]](../README.md#documentation-for-models) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to README]](../README.md)


