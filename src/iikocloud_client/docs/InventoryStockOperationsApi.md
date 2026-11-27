# iikocloud_client.InventoryStockOperationsApi

All URIs are relative to *https://api-ru.iiko.services*

Method | HTTP request | Description
------------- | ------------- | -------------
[**calculate_inventory_stock_operations**](InventoryStockOperationsApi.md#calculate_inventory_stock_operations) | **POST** /api/inventory/v1/stock-operations/calculate | Stock operations journal


# **calculate_inventory_stock_operations**
> StockOperationsCalculateResponse calculate_inventory_stock_operations(stock_operations_calculate_request, timeout=timeout)

Stock operations journal

Returns a single flat journal of stock operations across all movement document types for a period: incoming and outgoing invoices, sales acts, returns, internal transfers, production, disassembly, transformation and write-off acts

### Example

* Bearer Authentication (BearerAuth):

```python
import iikocloud_client
from iikocloud_client.models.stock_operations_calculate_request import StockOperationsCalculateRequest
from iikocloud_client.models.stock_operations_calculate_response import StockOperationsCalculateResponse
from iikocloud_client.rest import ApiException
from pprint import pprint

# Defining the host is optional and defaults to https://api-ru.iiko.services
# See configuration.py for a list of all supported configuration parameters.
configuration = iikocloud_client.Configuration(
    host = "https://api-ru.iiko.services"
)

# The client must configure the authentication and authorization parameters
# in accordance with the API server security policy.
# Examples for each auth method are provided below, use the example that
# satisfies your auth use case.

# Configure Bearer authorization: BearerAuth
configuration = iikocloud_client.Configuration(
    access_token = os.environ["BEARER_TOKEN"]
)

# Enter a context with an instance of the API client
async with iikocloud_client.ApiClient(configuration) as api_client:
    # Create an instance of the API class
    api_instance = iikocloud_client.InventoryStockOperationsApi(api_client)
    stock_operations_calculate_request = iikocloud_client.StockOperationsCalculateRequest() # StockOperationsCalculateRequest | Request parameters
    timeout = 56 # int | Default: <code>15</code></br> Example: <code>10</code></br> Timeout in seconds.  (optional)

    try:
        # Stock operations journal
        api_response = await api_instance.calculate_inventory_stock_operations(stock_operations_calculate_request, timeout=timeout)
        print("The response of InventoryStockOperationsApi->calculate_inventory_stock_operations:\n")
        pprint(api_response)
    except Exception as e:
        print("Exception when calling InventoryStockOperationsApi->calculate_inventory_stock_operations: %s\n" % e)
```



### Parameters


Name | Type | Description  | Notes
------------- | ------------- | ------------- | -------------
 **stock_operations_calculate_request** | [**StockOperationsCalculateRequest**](StockOperationsCalculateRequest.md)| Request parameters | 
 **timeout** | **int**| Default: &lt;code&gt;15&lt;/code&gt;&lt;/br&gt; Example: &lt;code&gt;10&lt;/code&gt;&lt;/br&gt; Timeout in seconds.  | [optional] 

### Return type

[**StockOperationsCalculateResponse**](StockOperationsCalculateResponse.md)

### Authorization

[BearerAuth](../README.md#BearerAuth)

### HTTP request headers

 - **Content-Type**: application/json
 - **Accept**: application/json

### HTTP response details

| Status code | Description | Response headers |
|-------------|-------------|------------------|
**200** | Successful response |  -  |
**400** | Invalid input data |  -  |
**401** | Unauthorized |  -  |
**403** | Access denied |  -  |
**429** | Too many requests |  -  |
**500** | Internal server error |  -  |
**502** | RMS returned a technical error |  -  |
**504** | RMS did not respond within the timeout |  -  |

[[Back to top]](#) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to Model list]](../README.md#documentation-for-models) [[Back to README]](../README.md)

