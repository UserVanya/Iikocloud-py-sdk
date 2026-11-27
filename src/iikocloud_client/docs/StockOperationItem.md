# StockOperationItem


## Properties

Name | Type | Description | Notes
------------ | ------------- | ------------- | -------------
**comment** | **str** | Document comment; only when returnFullDetails &#x3D; true | [optional] 
**cost_sum** | **float** | Signed cost amount: positive for receipt, negative for issue; rounded to 2 decimals | [optional] 
**counterparty_id** | **UUID** | Counterparty identifier (GUID); only for documents with a counterparty when returnFullDetails &#x3D; true | [optional] 
**counterparty_name** | **str** | Counterparty name; only for documents with a counterparty when returnFullDetails &#x3D; true | [optional] 
**var_date** | **datetime** | Document processing date | [optional] 
**direction** | **str** | Operation direction: IN — receipt, OUT — issue | [optional] 
**document_id** | **UUID** | Source document identifier (GUID) | [optional] 
**document_number** | **str** | Source document number | [optional] 
**group_name** | **str** | Product group name; only when returnFullDetails &#x3D; true | [optional] 
**operation_type** | **str** | Movement document type | [optional] 
**organization_id** | **UUID** | Organization identifier (GUID) | [optional] 
**parent_group_id** | **UUID** | Product group identifier (GUID); only when returnFullDetails &#x3D; true | [optional] 
**product_id** | **UUID** | Product identifier (GUID) | [optional] 
**product_name** | **str** | Product name; only when returnFullDetails &#x3D; true | [optional] 
**quantity** | **float** | Signed quantity: positive for receipt, negative for issue; rounded to 3 decimals | [optional] 
**related_store_id** | **UUID** | Second store of the operation (GUID); only for internal transfers when returnFullDetails &#x3D; true | [optional] 
**store_id** | **UUID** | Store identifier (GUID) | [optional] 
**store_name** | **str** | Store name; only when returnFullDetails &#x3D; true | [optional] 
**unit_id** | **UUID** | Main measure unit identifier (GUID); only when returnFullDetails &#x3D; true | [optional] 
**unit_name** | **str** | Main measure unit name; only when returnFullDetails &#x3D; true | [optional] 

## Example

```python
from iikocloud_client.models.stock_operation_item import StockOperationItem

# TODO update the JSON string below
json = "{}"
# create an instance of StockOperationItem from a JSON string
stock_operation_item_instance = StockOperationItem.from_json(json)
# print the JSON string representation of the object
print(StockOperationItem.to_json())

# convert the object into a dict
stock_operation_item_dict = stock_operation_item_instance.to_dict()
# create an instance of StockOperationItem from a dict
stock_operation_item_from_dict = StockOperationItem.from_dict(stock_operation_item_dict)
```
[[Back to Model list]](../README.md#documentation-for-models) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to README]](../README.md)


