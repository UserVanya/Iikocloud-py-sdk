# iikocloud_client.InventoryIndependentPriceListApi

All URIs are relative to *https://api-ru.iiko.services*

Method | HTTP request | Description
------------- | ------------- | -------------
[**create_inventory_independent_price_list**](InventoryIndependentPriceListApi.md#create_inventory_independent_price_list) | **POST** /api/inventory/v1/independent-price-list/create | Create an internal price list
[**delete_inventory_independent_price_list**](InventoryIndependentPriceListApi.md#delete_inventory_independent_price_list) | **POST** /api/inventory/v1/independent-price-list/delete | Delete an internal price list
[**list_inventory_independent_price_lists**](InventoryIndependentPriceListApi.md#list_inventory_independent_price_lists) | **POST** /api/inventory/v1/independent-price-list/list | Internal price list for a date
[**update_inventory_independent_price_list**](InventoryIndependentPriceListApi.md#update_inventory_independent_price_list) | **POST** /api/inventory/v1/independent-price-list/update | Update an internal price list


# **create_inventory_independent_price_list**
> IndependentPriceListSaveResponse create_inventory_independent_price_list(independent_price_list_create_request, timeout=timeout)

Create an internal price list

Creates an internal (independent) price list — restaurant purchase prices without a supplier — and returns its identifier. Products of forbidden types (services, containers, rates, modifiers) are rejected by validation

### Example

* Bearer Authentication (BearerAuth):

```python
import iikocloud_client
from iikocloud_client.models.independent_price_list_create_request import IndependentPriceListCreateRequest
from iikocloud_client.models.independent_price_list_save_response import IndependentPriceListSaveResponse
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
    api_instance = iikocloud_client.InventoryIndependentPriceListApi(api_client)
    independent_price_list_create_request = iikocloud_client.IndependentPriceListCreateRequest() # IndependentPriceListCreateRequest | Request parameters
    timeout = 56 # int | Default: <code>15</code></br> Example: <code>10</code></br> Timeout in seconds.  (optional)

    try:
        # Create an internal price list
        api_response = await api_instance.create_inventory_independent_price_list(independent_price_list_create_request, timeout=timeout)
        print("The response of InventoryIndependentPriceListApi->create_inventory_independent_price_list:\n")
        pprint(api_response)
    except Exception as e:
        print("Exception when calling InventoryIndependentPriceListApi->create_inventory_independent_price_list: %s\n" % e)
```



### Parameters


Name | Type | Description  | Notes
------------- | ------------- | ------------- | -------------
 **independent_price_list_create_request** | [**IndependentPriceListCreateRequest**](IndependentPriceListCreateRequest.md)| Request parameters | 
 **timeout** | **int**| Default: &lt;code&gt;15&lt;/code&gt;&lt;/br&gt; Example: &lt;code&gt;10&lt;/code&gt;&lt;/br&gt; Timeout in seconds.  | [optional] 

### Return type

[**IndependentPriceListSaveResponse**](IndependentPriceListSaveResponse.md)

### Authorization

[BearerAuth](../README.md#BearerAuth)

### HTTP request headers

 - **Content-Type**: application/json
 - **Accept**: application/json

### HTTP response details

| Status code | Description | Response headers |
|-------------|-------------|------------------|
**200** | Price list saved |  -  |
**400** | Invalid request data or price list validation error |  -  |
**401** | Unauthorized |  -  |
**403** | Forbidden: the organization is out of the API key scope |  -  |
**405** | Method not allowed |  -  |
**429** | Too many requests |  -  |
**500** | Internal server error |  -  |
**502** | Upstream error |  -  |
**504** | Upstream timeout |  -  |

[[Back to top]](#) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to Model list]](../README.md#documentation-for-models) [[Back to README]](../README.md)

# **delete_inventory_independent_price_list**
> IndependentPriceListDeleteResponse delete_inventory_independent_price_list(independent_price_list_delete_request, timeout=timeout)

Delete an internal price list

Deletes an internal (independent) price list by identifier

### Example

* Bearer Authentication (BearerAuth):

```python
import iikocloud_client
from iikocloud_client.models.independent_price_list_delete_request import IndependentPriceListDeleteRequest
from iikocloud_client.models.independent_price_list_delete_response import IndependentPriceListDeleteResponse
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
    api_instance = iikocloud_client.InventoryIndependentPriceListApi(api_client)
    independent_price_list_delete_request = iikocloud_client.IndependentPriceListDeleteRequest() # IndependentPriceListDeleteRequest | Request parameters
    timeout = 56 # int | Default: <code>15</code></br> Example: <code>10</code></br> Timeout in seconds.  (optional)

    try:
        # Delete an internal price list
        api_response = await api_instance.delete_inventory_independent_price_list(independent_price_list_delete_request, timeout=timeout)
        print("The response of InventoryIndependentPriceListApi->delete_inventory_independent_price_list:\n")
        pprint(api_response)
    except Exception as e:
        print("Exception when calling InventoryIndependentPriceListApi->delete_inventory_independent_price_list: %s\n" % e)
```



### Parameters


Name | Type | Description  | Notes
------------- | ------------- | ------------- | -------------
 **independent_price_list_delete_request** | [**IndependentPriceListDeleteRequest**](IndependentPriceListDeleteRequest.md)| Request parameters | 
 **timeout** | **int**| Default: &lt;code&gt;15&lt;/code&gt;&lt;/br&gt; Example: &lt;code&gt;10&lt;/code&gt;&lt;/br&gt; Timeout in seconds.  | [optional] 

### Return type

[**IndependentPriceListDeleteResponse**](IndependentPriceListDeleteResponse.md)

### Authorization

[BearerAuth](../README.md#BearerAuth)

### HTTP request headers

 - **Content-Type**: application/json
 - **Accept**: application/json

### HTTP response details

| Status code | Description | Response headers |
|-------------|-------------|------------------|
**200** | Price list deleted |  -  |
**400** | Invalid request data |  -  |
**401** | Unauthorized |  -  |
**403** | Forbidden: the organization is out of the API key scope |  -  |
**404** | Price list not found |  -  |
**405** | Method not allowed |  -  |
**429** | Too many requests |  -  |
**500** | Internal server error |  -  |
**502** | Upstream error |  -  |
**504** | Upstream timeout |  -  |

[[Back to top]](#) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to Model list]](../README.md#documentation-for-models) [[Back to README]](../README.md)

# **list_inventory_independent_price_lists**
> IndependentPriceListListResponse list_inventory_independent_price_lists(independent_price_list_list_request, timeout=timeout)

Internal price list for a date

Returns the internal (independent) price list active on the date — restaurant purchase prices without a supplier. This is neither a supplier price list nor a sales price. A date without a price list returns a successful response with an empty item list

### Example

* Bearer Authentication (BearerAuth):

```python
import iikocloud_client
from iikocloud_client.models.independent_price_list_list_request import IndependentPriceListListRequest
from iikocloud_client.models.independent_price_list_list_response import IndependentPriceListListResponse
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
    api_instance = iikocloud_client.InventoryIndependentPriceListApi(api_client)
    independent_price_list_list_request = iikocloud_client.IndependentPriceListListRequest() # IndependentPriceListListRequest | Request parameters
    timeout = 56 # int | Default: <code>15</code></br> Example: <code>10</code></br> Timeout in seconds.  (optional)

    try:
        # Internal price list for a date
        api_response = await api_instance.list_inventory_independent_price_lists(independent_price_list_list_request, timeout=timeout)
        print("The response of InventoryIndependentPriceListApi->list_inventory_independent_price_lists:\n")
        pprint(api_response)
    except Exception as e:
        print("Exception when calling InventoryIndependentPriceListApi->list_inventory_independent_price_lists: %s\n" % e)
```



### Parameters


Name | Type | Description  | Notes
------------- | ------------- | ------------- | -------------
 **independent_price_list_list_request** | [**IndependentPriceListListRequest**](IndependentPriceListListRequest.md)| Request parameters | 
 **timeout** | **int**| Default: &lt;code&gt;15&lt;/code&gt;&lt;/br&gt; Example: &lt;code&gt;10&lt;/code&gt;&lt;/br&gt; Timeout in seconds.  | [optional] 

### Return type

[**IndependentPriceListListResponse**](IndependentPriceListListResponse.md)

### Authorization

[BearerAuth](../README.md#BearerAuth)

### HTTP request headers

 - **Content-Type**: application/json
 - **Accept**: application/json

### HTTP response details

| Status code | Description | Response headers |
|-------------|-------------|------------------|
**200** | Successful response |  -  |
**400** | Invalid request data |  -  |
**401** | Unauthorized |  -  |
**403** | Forbidden: the organization is out of the API key scope |  -  |
**405** | Method not allowed |  -  |
**429** | Too many requests |  -  |
**500** | Internal server error |  -  |
**502** | Upstream error |  -  |
**504** | Upstream timeout |  -  |

[[Back to top]](#) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to Model list]](../README.md#documentation-for-models) [[Back to README]](../README.md)

# **update_inventory_independent_price_list**
> IndependentPriceListSaveResponse update_inventory_independent_price_list(independent_price_list_update_request, timeout=timeout)

Update an internal price list

Overwrites the items of an existing internal (independent) price list. The price list is identified by the pair «identifier + start date»: to move the start date, delete the price list and create a new one

### Example

* Bearer Authentication (BearerAuth):

```python
import iikocloud_client
from iikocloud_client.models.independent_price_list_save_response import IndependentPriceListSaveResponse
from iikocloud_client.models.independent_price_list_update_request import IndependentPriceListUpdateRequest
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
    api_instance = iikocloud_client.InventoryIndependentPriceListApi(api_client)
    independent_price_list_update_request = iikocloud_client.IndependentPriceListUpdateRequest() # IndependentPriceListUpdateRequest | Request parameters
    timeout = 56 # int | Default: <code>15</code></br> Example: <code>10</code></br> Timeout in seconds.  (optional)

    try:
        # Update an internal price list
        api_response = await api_instance.update_inventory_independent_price_list(independent_price_list_update_request, timeout=timeout)
        print("The response of InventoryIndependentPriceListApi->update_inventory_independent_price_list:\n")
        pprint(api_response)
    except Exception as e:
        print("Exception when calling InventoryIndependentPriceListApi->update_inventory_independent_price_list: %s\n" % e)
```



### Parameters


Name | Type | Description  | Notes
------------- | ------------- | ------------- | -------------
 **independent_price_list_update_request** | [**IndependentPriceListUpdateRequest**](IndependentPriceListUpdateRequest.md)| Request parameters | 
 **timeout** | **int**| Default: &lt;code&gt;15&lt;/code&gt;&lt;/br&gt; Example: &lt;code&gt;10&lt;/code&gt;&lt;/br&gt; Timeout in seconds.  | [optional] 

### Return type

[**IndependentPriceListSaveResponse**](IndependentPriceListSaveResponse.md)

### Authorization

[BearerAuth](../README.md#BearerAuth)

### HTTP request headers

 - **Content-Type**: application/json
 - **Accept**: application/json

### HTTP response details

| Status code | Description | Response headers |
|-------------|-------------|------------------|
**200** | Price list saved |  -  |
**400** | Invalid request data or price list validation error |  -  |
**401** | Unauthorized |  -  |
**403** | Forbidden: the organization is out of the API key scope |  -  |
**404** | Price list not found |  -  |
**405** | Method not allowed |  -  |
**429** | Too many requests |  -  |
**500** | Internal server error |  -  |
**502** | Upstream error |  -  |
**504** | Upstream timeout |  -  |

[[Back to top]](#) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to Model list]](../README.md#documentation-for-models) [[Back to README]](../README.md)

