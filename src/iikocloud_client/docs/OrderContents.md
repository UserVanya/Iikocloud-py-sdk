# OrderContents


## Properties

Name | Type | Description | Notes
------------ | ------------- | ------------- | -------------
**actual_delivery_date** | **str** | Actual delivery date | [optional] 
**address** | **str** | Address | [optional] 
**approved_by** | **str** | Approved by | [optional] 
**approved_on** | **str** | Approved on | [optional] 
**available_actions** | **List[str]** | Available actions | [optional] 
**change_log** | [**List[OrderHistoryItem]**](OrderHistoryItem.md) | Change log | [optional] 
**comment** | **str** | Comment | [optional] 
**delivery_cost** | **float** | Delivery cost | [optional] 
**draft_number** | **str** | Draft number | [optional] 
**due_date** | **str** | Due date | [optional] 
**engine_products** | **str** | Products source code | [optional] 
**invoice** | **str** | Invoice | [optional] 
**is_items_edited_manually** | **bool** | Items edited manually | [optional] 
**items** | [**List[OrderItem]**](OrderItem.md) | Array of order items | [optional] 
**minimum_amount** | **float** | Minimum order amount | [optional] 
**number** | **str** | Order number | [optional] 
**planned_delivery_date** | **str** | Planned delivery date | [optional] 
**shipment** | **str** | Shipment | [optional] 
**skip_sending_email** | **bool** | Do not send email notification | [optional] 
**store** | **str** | Store | [optional] 
**supplier** | **str** | Supplier | [optional] 

## Example

```python
from iikocloud_client.models.order_contents import OrderContents

# TODO update the JSON string below
json = "{}"
# create an instance of OrderContents from a JSON string
order_contents_instance = OrderContents.from_json(json)
# print the JSON string representation of the object
print(OrderContents.to_json())

# convert the object into a dict
order_contents_dict = order_contents_instance.to_dict()
# create an instance of OrderContents from a dict
order_contents_from_dict = OrderContents.from_dict(order_contents_dict)
```
[[Back to Model list]](../README.md#documentation-for-models) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to README]](../README.md)


