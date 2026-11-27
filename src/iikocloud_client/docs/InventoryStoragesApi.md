# iikocloud_client.InventoryStoragesApi

All URIs are relative to *https://api-ru.iiko.services*

Method | HTTP request | Description
------------- | ------------- | -------------
[**list_inventory_storages_v2**](InventoryStoragesApi.md#list_inventory_storages_v2) | **POST** /api/inventory/v2/storages/list | Get storages list


# **list_inventory_storages_v2**
> StorageListResponse list_inventory_storages_v2(storages_list_request, timeout=timeout)

Get storages list

Returns the list of storages (warehouses) with optional filtering and pagination

### Example

* Bearer Authentication (BearerAuth):

```python
import iikocloud_client
from iikocloud_client.models.storage_list_response import StorageListResponse
from iikocloud_client.models.storages_list_request import StoragesListRequest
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
    api_instance = iikocloud_client.InventoryStoragesApi(api_client)
    storages_list_request = iikocloud_client.StoragesListRequest() # StoragesListRequest | Request parameters
    timeout = 56 # int | Default: <code>15</code></br> Example: <code>10</code></br> Timeout in seconds.  (optional)

    try:
        # Get storages list
        api_response = await api_instance.list_inventory_storages_v2(storages_list_request, timeout=timeout)
        print("The response of InventoryStoragesApi->list_inventory_storages_v2:\n")
        pprint(api_response)
    except Exception as e:
        print("Exception when calling InventoryStoragesApi->list_inventory_storages_v2: %s\n" % e)
```



### Parameters


Name | Type | Description  | Notes
------------- | ------------- | ------------- | -------------
 **storages_list_request** | [**StoragesListRequest**](StoragesListRequest.md)| Request parameters | 
 **timeout** | **int**| Default: &lt;code&gt;15&lt;/code&gt;&lt;/br&gt; Example: &lt;code&gt;10&lt;/code&gt;&lt;/br&gt; Timeout in seconds.  | [optional] 

### Return type

[**StorageListResponse**](StorageListResponse.md)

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
**429** | Too many requests |  -  |
**500** | Internal server error |  -  |

[[Back to top]](#) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to Model list]](../README.md#documentation-for-models) [[Back to README]](../README.md)

