# Order


## Properties

Name | Type | Description | Notes
------------ | ------------- | ------------- | -------------
**actual_delivery_date** | **str** | Actual delivery date for the order | [optional] 
**child_order_id** | **int** | Child order identifier (additional/split order) | [optional] 
**created_at** | **str** | Order creation date | [optional] 
**created_by** | **str** | User or system that created the order | [optional] 
**deleted** | **bool** | Flag indicating logical deletion of the order | [optional] 
**due_date** | **str** | Deadline for processing the order within the workflow | [optional] 
**external_order_id** | **str** | Order identifier in the external system | [optional] 
**id** | **int** | Internal order identifier | [optional] 
**incoming_invoice_id** | **str** | Identifier of the incoming invoice (INCOMING_INVOICE) | [optional] 
**initial_shipment** | **str** | Identifier of the initial shipment for the order | [optional] 
**lock_status** | **str** | Order lock status | [optional] 
**order_contents** | [**OrderContents**](OrderContents.md) | Structure containing order contents | [optional] 
**order_number** | **str** | External order number from the accounting system (ERP/receiving/supply) | [optional] 
**order_status** | **str** | Current order status | [optional] 
**order_type** | **str** | Order type | [optional] 
**outgoing_invoice_id** | **str** | Identifier of the outgoing invoice (OUTGOING_INVOICE) | [optional] 
**parent_order_id** | **int** | Parent order identifier (for chains of related orders) | [optional] 
**planned_delivery_date** | **str** | Planned delivery date to the restaurant | [optional] 
**production_order_id** | **str** | Identifier of the related production order | [optional] 
**saved_in_iiko** | **bool** | Flag indicating that the order is saved in iiko | [optional] 
**store_configuration_id** | **int** | Identifier of the restaurant configuration for which the order was created | [optional] 
**store_supplier_id** | **int** | Identifier of the restaurant–supplier mapping | [optional] 
**supplier_id** | **str** | Supplier identifier in the external system | [optional] 
**updated_at** | **str** | Date and time of the last order update | [optional] 
**updated_by** | **str** | User or system that made the last update | [optional] 
**workflow_id** | **int** | Identifier of the process to which the order belongs | [optional] 
**workflow_stage** | **str** | Current workflow stage for the order | [optional] 

## Example

```python
from iikocloud_client.models.order import Order

# TODO update the JSON string below
json = "{}"
# create an instance of Order from a JSON string
order_instance = Order.from_json(json)
# print the JSON string representation of the object
print(Order.to_json())

# convert the object into a dict
order_dict = order_instance.to_dict()
# create an instance of Order from a dict
order_from_dict = Order.from_dict(order_dict)
```
[[Back to Model list]](../README.md#documentation-for-models) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to README]](../README.md)


