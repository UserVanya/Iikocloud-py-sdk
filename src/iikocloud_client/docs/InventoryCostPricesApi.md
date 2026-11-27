# iikocloud_client.InventoryCostPricesApi

All URIs are relative to *https://api-ru.iiko.services*

Method | HTTP request | Description
------------- | ------------- | -------------
[**calculate_inventory_cost_prices**](InventoryCostPricesApi.md#calculate_inventory_cost_prices) | **POST** /api/inventory/v1/costings/calculate | Get cost prices for nomenclature items
[**calculate_inventory_cost_prices_v2**](InventoryCostPricesApi.md#calculate_inventory_cost_prices_v2) | **POST** /api/inventory/v2/costings/calculate | Get cost prices for nomenclature items


# **calculate_inventory_cost_prices**
> GetCostPricesResponse calculate_inventory_cost_prices(get_cost_prices_request, timeout=timeout)

Get cost prices for nomenclature items

Returns the warehouse accounting cost price of nomenclature items as of the specified date. This is the warehouse accounting price based on actual stock movements, not the reference product cost (the costPrice field in the nomenclature response)

### Example

* Bearer Authentication (BearerAuth):

```python
import iikocloud_client
from iikocloud_client.models.get_cost_prices_request import GetCostPricesRequest
from iikocloud_client.models.get_cost_prices_response import GetCostPricesResponse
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
    api_instance = iikocloud_client.InventoryCostPricesApi(api_client)
    get_cost_prices_request = iikocloud_client.GetCostPricesRequest() # GetCostPricesRequest | Cost prices request parameters
    timeout = 56 # int | Default: <code>15</code></br> Example: <code>10</code></br> Timeout in seconds.  (optional)

    try:
        # Get cost prices for nomenclature items
        api_response = await api_instance.calculate_inventory_cost_prices(get_cost_prices_request, timeout=timeout)
        print("The response of InventoryCostPricesApi->calculate_inventory_cost_prices:\n")
        pprint(api_response)
    except Exception as e:
        print("Exception when calling InventoryCostPricesApi->calculate_inventory_cost_prices: %s\n" % e)
```



### Parameters


Name | Type | Description  | Notes
------------- | ------------- | ------------- | -------------
 **get_cost_prices_request** | [**GetCostPricesRequest**](GetCostPricesRequest.md)| Cost prices request parameters | 
 **timeout** | **int**| Default: &lt;code&gt;15&lt;/code&gt;&lt;/br&gt; Example: &lt;code&gt;10&lt;/code&gt;&lt;/br&gt; Timeout in seconds.  | [optional] 

### Return type

[**GetCostPricesResponse**](GetCostPricesResponse.md)

### Authorization

[BearerAuth](../README.md#BearerAuth)

### HTTP request headers

 - **Content-Type**: application/json
 - **Accept**: application/json

### HTTP response details

| Status code | Description | Response headers |
|-------------|-------------|------------------|
**200** | Successful response |  -  |
**400** | Invalid request (validation/invalid JSON) |  -  |
**401** | Unauthorized |  -  |
**405** | Method not allowed (POST expected) |  -  |
**429** | Too many requests |  -  |
**500** | Internal server error |  -  |

[[Back to top]](#) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to Model list]](../README.md#documentation-for-models) [[Back to README]](../README.md)

# **calculate_inventory_cost_prices_v2**
> GetCostPricesResponseV2 calculate_inventory_cost_prices_v2(get_cost_prices_request_v2, timeout=timeout)

Get cost prices for nomenclature items

Returns the warehouse accounting cost price of nomenclature items as of the specified date. This is the warehouse accounting price based on actual stock movements, not the reference product cost (the costPrice field in the nomenclature response)

### Example

* Bearer Authentication (BearerAuth):

```python
import iikocloud_client
from iikocloud_client.models.get_cost_prices_request_v2 import GetCostPricesRequestV2
from iikocloud_client.models.get_cost_prices_response_v2 import GetCostPricesResponseV2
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
    api_instance = iikocloud_client.InventoryCostPricesApi(api_client)
    get_cost_prices_request_v2 = iikocloud_client.GetCostPricesRequestV2() # GetCostPricesRequestV2 | Cost prices request parameters
    timeout = 56 # int | Default: <code>15</code></br> Example: <code>10</code></br> Timeout in seconds.  (optional)

    try:
        # Get cost prices for nomenclature items
        api_response = await api_instance.calculate_inventory_cost_prices_v2(get_cost_prices_request_v2, timeout=timeout)
        print("The response of InventoryCostPricesApi->calculate_inventory_cost_prices_v2:\n")
        pprint(api_response)
    except Exception as e:
        print("Exception when calling InventoryCostPricesApi->calculate_inventory_cost_prices_v2: %s\n" % e)
```



### Parameters


Name | Type | Description  | Notes
------------- | ------------- | ------------- | -------------
 **get_cost_prices_request_v2** | [**GetCostPricesRequestV2**](GetCostPricesRequestV2.md)| Cost prices request parameters | 
 **timeout** | **int**| Default: &lt;code&gt;15&lt;/code&gt;&lt;/br&gt; Example: &lt;code&gt;10&lt;/code&gt;&lt;/br&gt; Timeout in seconds.  | [optional] 

### Return type

[**GetCostPricesResponseV2**](GetCostPricesResponseV2.md)

### Authorization

[BearerAuth](../README.md#BearerAuth)

### HTTP request headers

 - **Content-Type**: application/json
 - **Accept**: application/json

### HTTP response details

| Status code | Description | Response headers |
|-------------|-------------|------------------|
**200** | Successful response |  -  |
**400** | Invalid request (validation/invalid JSON) |  -  |
**401** | Unauthorized |  -  |
**405** | Method not allowed (POST expected) |  -  |
**429** | Too many requests |  -  |
**500** | Internal server error |  -  |

[[Back to top]](#) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to Model list]](../README.md#documentation-for-models) [[Back to README]](../README.md)

