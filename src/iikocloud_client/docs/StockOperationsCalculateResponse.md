# StockOperationsCalculateResponse


## Properties

Name | Type | Description | Notes
------------ | ------------- | ------------- | -------------
**date_from** | **datetime** | Period start from the request | [optional] 
**date_to** | **datetime** | Period end from the request | [optional] 
**items** | [**List[StockOperationItem]**](StockOperationItem.md) | Stock operation journal rows | [optional] 
**limit** | **int** | limit value from the request | [optional] 
**offset** | **int** | offset value from the request | [optional] 
**total_count** | **int** | Total number of rows before pagination | [optional] 

## Example

```python
from iikocloud_client.models.stock_operations_calculate_response import StockOperationsCalculateResponse

# TODO update the JSON string below
json = "{}"
# create an instance of StockOperationsCalculateResponse from a JSON string
stock_operations_calculate_response_instance = StockOperationsCalculateResponse.from_json(json)
# print the JSON string representation of the object
print(StockOperationsCalculateResponse.to_json())

# convert the object into a dict
stock_operations_calculate_response_dict = stock_operations_calculate_response_instance.to_dict()
# create an instance of StockOperationsCalculateResponse from a dict
stock_operations_calculate_response_from_dict = StockOperationsCalculateResponse.from_dict(stock_operations_calculate_response_dict)
```
[[Back to Model list]](../README.md#documentation-for-models) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to README]](../README.md)


