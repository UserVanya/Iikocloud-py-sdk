# OrderListFilters


## Properties

Name | Type | Description | Notes
------------ | ------------- | ------------- | -------------
**created_at_from** | **str** | Created from | [optional] 
**created_at_to** | **str** | Created to | [optional] 
**due_date_from** | **str** | Due date from | [optional] 
**due_date_to** | **str** | Due date to | [optional] 
**order_status** | **str** | Order status (DRAFT, APPROVED, APPROVE_BY_MANAGER, APPROVE_BY_HQ, SENT, SEND_ERROR, RECEIVED, CONFIRMED, CONFIRMED_AMENDED, DECLINED, WAIT_SHIPMENT, SHIPMENT_PROCESSING, SHIPPED, ACCEPTED, ACCEPTED_DISCREPANCY, REGISTERED, WAITING_REGISTER, REGISTER_FAIL, PROCESSED, CANCELLED) | [optional] 
**order_type** | **str** | Order type (EXTERNAL, PDC, INTERNAL_TRANSFER, MIX_CART, WEB_PDC, MANUAL_ORDER, SYSTEM_EXTERNAL, SYSTEM_INTERNAL_TRANSFER, EXTERNAL_CUSTOMER) | [optional] 
**updated_at_from** | **str** | Updated from | [optional] 
**updated_at_to** | **str** | Updated to | [optional] 

## Example

```python
from iikocloud_client.models.order_list_filters import OrderListFilters

# TODO update the JSON string below
json = "{}"
# create an instance of OrderListFilters from a JSON string
order_list_filters_instance = OrderListFilters.from_json(json)
# print the JSON string representation of the object
print(OrderListFilters.to_json())

# convert the object into a dict
order_list_filters_dict = order_list_filters_instance.to_dict()
# create an instance of OrderListFilters from a dict
order_list_filters_from_dict = OrderListFilters.from_dict(order_list_filters_dict)
```
[[Back to Model list]](../README.md#documentation-for-models) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to README]](../README.md)


