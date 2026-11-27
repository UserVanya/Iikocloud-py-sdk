# iikocloud_client.InventoryCounteragentsApi

All URIs are relative to *https://api-ru.iiko.services*

Method | HTTP request | Description
------------- | ------------- | -------------
[**create_inventory_counteragent**](InventoryCounteragentsApi.md#create_inventory_counteragent) | **POST** /api/inventory/v1/counteragents/create | Create counteragent
[**create_inventory_supplier_price_list**](InventoryCounteragentsApi.md#create_inventory_supplier_price_list) | **POST** /api/inventory/v1/counteragents/pricelist/create | Create a supplier price list
[**delete_inventory_supplier_price_list**](InventoryCounteragentsApi.md#delete_inventory_supplier_price_list) | **POST** /api/inventory/v1/counteragents/pricelist/delete | Delete a supplier price list
[**get_inventory_counteragent**](InventoryCounteragentsApi.md#get_inventory_counteragent) | **POST** /api/inventory/v1/counteragents/get | Get counteragent
[**list_inventory_counteragents**](InventoryCounteragentsApi.md#list_inventory_counteragents) | **POST** /api/inventory/v1/counteragents/list | Get counteragents list
[**list_inventory_supplier_price_list**](InventoryCounteragentsApi.md#list_inventory_supplier_price_list) | **POST** /api/inventory/v1/counteragents/pricelist/list | Get supplier price list
[**update_inventory_counteragent**](InventoryCounteragentsApi.md#update_inventory_counteragent) | **POST** /api/inventory/v1/counteragents/update | Update counteragent
[**update_inventory_supplier_price_list**](InventoryCounteragentsApi.md#update_inventory_supplier_price_list) | **POST** /api/inventory/v1/counteragents/pricelist/update | Update a supplier price list


# **create_inventory_counteragent**
> SaveCounteragentResponse create_inventory_counteragent(create_counteragent_request, timeout=timeout)

Create counteragent

Creates a counteragent with the full set of supplier card details

### Example

* Bearer Authentication (BearerAuth):

```python
import iikocloud_client
from iikocloud_client.models.create_counteragent_request import CreateCounteragentRequest
from iikocloud_client.models.save_counteragent_response import SaveCounteragentResponse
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
    api_instance = iikocloud_client.InventoryCounteragentsApi(api_client)
    create_counteragent_request = iikocloud_client.CreateCounteragentRequest() # CreateCounteragentRequest | Request parameters
    timeout = 56 # int | Default: <code>15</code></br> Example: <code>10</code></br> Timeout in seconds.  (optional)

    try:
        # Create counteragent
        api_response = await api_instance.create_inventory_counteragent(create_counteragent_request, timeout=timeout)
        print("The response of InventoryCounteragentsApi->create_inventory_counteragent:\n")
        pprint(api_response)
    except Exception as e:
        print("Exception when calling InventoryCounteragentsApi->create_inventory_counteragent: %s\n" % e)
```



### Parameters


Name | Type | Description  | Notes
------------- | ------------- | ------------- | -------------
 **create_counteragent_request** | [**CreateCounteragentRequest**](CreateCounteragentRequest.md)| Request parameters | 
 **timeout** | **int**| Default: &lt;code&gt;15&lt;/code&gt;&lt;/br&gt; Example: &lt;code&gt;10&lt;/code&gt;&lt;/br&gt; Timeout in seconds.  | [optional] 

### Return type

[**SaveCounteragentResponse**](SaveCounteragentResponse.md)

### Authorization

[BearerAuth](../README.md#BearerAuth)

### HTTP request headers

 - **Content-Type**: application/json
 - **Accept**: application/json

### HTTP response details

| Status code | Description | Response headers |
|-------------|-------------|------------------|
**201** | Counteragent created |  -  |
**400** | Invalid input data |  -  |
**401** | Unauthorized |  -  |
**403** | Access forbidden |  -  |
**405** | Method not allowed |  -  |
**409** | A counteragent with the same unique requisites (code, GLN, INN, name) already exists |  -  |
**429** | Too many requests |  -  |
**500** | Internal server error |  -  |
**502** | Internal API server error |  -  |

[[Back to top]](#) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to Model list]](../README.md#documentation-for-models) [[Back to README]](../README.md)

# **create_inventory_supplier_price_list**
> SupplierPriceListSaveResponse create_inventory_supplier_price_list(supplier_price_list_create_request, timeout=timeout)

Create a supplier price list

Creates a supplier price list — a set of «our product ↔ supplier product» links with a purchase price and allowed deviation — and returns its identifier. The counterparty must be a supplier; duplicate links are rejected by validation

### Example

* Bearer Authentication (BearerAuth):

```python
import iikocloud_client
from iikocloud_client.models.supplier_price_list_create_request import SupplierPriceListCreateRequest
from iikocloud_client.models.supplier_price_list_save_response import SupplierPriceListSaveResponse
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
    api_instance = iikocloud_client.InventoryCounteragentsApi(api_client)
    supplier_price_list_create_request = iikocloud_client.SupplierPriceListCreateRequest() # SupplierPriceListCreateRequest | Request parameters
    timeout = 56 # int | Default: <code>15</code></br> Example: <code>10</code></br> Timeout in seconds.  (optional)

    try:
        # Create a supplier price list
        api_response = await api_instance.create_inventory_supplier_price_list(supplier_price_list_create_request, timeout=timeout)
        print("The response of InventoryCounteragentsApi->create_inventory_supplier_price_list:\n")
        pprint(api_response)
    except Exception as e:
        print("Exception when calling InventoryCounteragentsApi->create_inventory_supplier_price_list: %s\n" % e)
```



### Parameters


Name | Type | Description  | Notes
------------- | ------------- | ------------- | -------------
 **supplier_price_list_create_request** | [**SupplierPriceListCreateRequest**](SupplierPriceListCreateRequest.md)| Request parameters | 
 **timeout** | **int**| Default: &lt;code&gt;15&lt;/code&gt;&lt;/br&gt; Example: &lt;code&gt;10&lt;/code&gt;&lt;/br&gt; Timeout in seconds.  | [optional] 

### Return type

[**SupplierPriceListSaveResponse**](SupplierPriceListSaveResponse.md)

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
**404** | Counterparty not found |  -  |
**405** | Method not allowed |  -  |
**429** | Too many requests |  -  |
**500** | Internal server error |  -  |
**502** | Upstream error |  -  |
**504** | Upstream timeout |  -  |

[[Back to top]](#) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to Model list]](../README.md#documentation-for-models) [[Back to README]](../README.md)

# **delete_inventory_supplier_price_list**
> SupplierPriceListDeleteResponse delete_inventory_supplier_price_list(supplier_price_list_delete_request, timeout=timeout)

Delete a supplier price list

Deletes a supplier price list by identifier

### Example

* Bearer Authentication (BearerAuth):

```python
import iikocloud_client
from iikocloud_client.models.supplier_price_list_delete_request import SupplierPriceListDeleteRequest
from iikocloud_client.models.supplier_price_list_delete_response import SupplierPriceListDeleteResponse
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
    api_instance = iikocloud_client.InventoryCounteragentsApi(api_client)
    supplier_price_list_delete_request = iikocloud_client.SupplierPriceListDeleteRequest() # SupplierPriceListDeleteRequest | Request parameters
    timeout = 56 # int | Default: <code>15</code></br> Example: <code>10</code></br> Timeout in seconds.  (optional)

    try:
        # Delete a supplier price list
        api_response = await api_instance.delete_inventory_supplier_price_list(supplier_price_list_delete_request, timeout=timeout)
        print("The response of InventoryCounteragentsApi->delete_inventory_supplier_price_list:\n")
        pprint(api_response)
    except Exception as e:
        print("Exception when calling InventoryCounteragentsApi->delete_inventory_supplier_price_list: %s\n" % e)
```



### Parameters


Name | Type | Description  | Notes
------------- | ------------- | ------------- | -------------
 **supplier_price_list_delete_request** | [**SupplierPriceListDeleteRequest**](SupplierPriceListDeleteRequest.md)| Request parameters | 
 **timeout** | **int**| Default: &lt;code&gt;15&lt;/code&gt;&lt;/br&gt; Example: &lt;code&gt;10&lt;/code&gt;&lt;/br&gt; Timeout in seconds.  | [optional] 

### Return type

[**SupplierPriceListDeleteResponse**](SupplierPriceListDeleteResponse.md)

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

# **get_inventory_counteragent**
> Counteragent get_inventory_counteragent(get_counteragent_request, timeout=timeout)

Get counteragent

Returns a counteragent card by its identifier

### Example

* Bearer Authentication (BearerAuth):

```python
import iikocloud_client
from iikocloud_client.models.counteragent import Counteragent
from iikocloud_client.models.get_counteragent_request import GetCounteragentRequest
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
    api_instance = iikocloud_client.InventoryCounteragentsApi(api_client)
    get_counteragent_request = iikocloud_client.GetCounteragentRequest() # GetCounteragentRequest | Request parameters
    timeout = 56 # int | Default: <code>15</code></br> Example: <code>10</code></br> Timeout in seconds.  (optional)

    try:
        # Get counteragent
        api_response = await api_instance.get_inventory_counteragent(get_counteragent_request, timeout=timeout)
        print("The response of InventoryCounteragentsApi->get_inventory_counteragent:\n")
        pprint(api_response)
    except Exception as e:
        print("Exception when calling InventoryCounteragentsApi->get_inventory_counteragent: %s\n" % e)
```



### Parameters


Name | Type | Description  | Notes
------------- | ------------- | ------------- | -------------
 **get_counteragent_request** | [**GetCounteragentRequest**](GetCounteragentRequest.md)| Request parameters | 
 **timeout** | **int**| Default: &lt;code&gt;15&lt;/code&gt;&lt;/br&gt; Example: &lt;code&gt;10&lt;/code&gt;&lt;/br&gt; Timeout in seconds.  | [optional] 

### Return type

[**Counteragent**](Counteragent.md)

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
**403** | Access forbidden |  -  |
**404** | Counteragent not found |  -  |
**405** | Method not allowed |  -  |
**429** | Too many requests |  -  |
**500** | Internal server error |  -  |

[[Back to top]](#) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to Model list]](../README.md#documentation-for-models) [[Back to README]](../README.md)

# **list_inventory_counteragents**
> GetCounteragentsResponse list_inventory_counteragents(get_counteragents_request, timeout=timeout)

Get counteragents list

Gets a list of counteragents with pagination and optional filtering by type, deletion flag and revision

### Example

* Bearer Authentication (BearerAuth):

```python
import iikocloud_client
from iikocloud_client.models.get_counteragents_request import GetCounteragentsRequest
from iikocloud_client.models.get_counteragents_response import GetCounteragentsResponse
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
    api_instance = iikocloud_client.InventoryCounteragentsApi(api_client)
    get_counteragents_request = iikocloud_client.GetCounteragentsRequest() # GetCounteragentsRequest | Request parameters
    timeout = 56 # int | Default: <code>15</code></br> Example: <code>10</code></br> Timeout in seconds.  (optional)

    try:
        # Get counteragents list
        api_response = await api_instance.list_inventory_counteragents(get_counteragents_request, timeout=timeout)
        print("The response of InventoryCounteragentsApi->list_inventory_counteragents:\n")
        pprint(api_response)
    except Exception as e:
        print("Exception when calling InventoryCounteragentsApi->list_inventory_counteragents: %s\n" % e)
```



### Parameters


Name | Type | Description  | Notes
------------- | ------------- | ------------- | -------------
 **get_counteragents_request** | [**GetCounteragentsRequest**](GetCounteragentsRequest.md)| Request parameters | 
 **timeout** | **int**| Default: &lt;code&gt;15&lt;/code&gt;&lt;/br&gt; Example: &lt;code&gt;10&lt;/code&gt;&lt;/br&gt; Timeout in seconds.  | [optional] 

### Return type

[**GetCounteragentsResponse**](GetCounteragentsResponse.md)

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
**403** | Access forbidden |  -  |
**405** | Method not allowed |  -  |
**429** | Too many requests |  -  |
**500** | Internal server error |  -  |

[[Back to top]](#) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to Model list]](../README.md#documentation-for-models) [[Back to README]](../README.md)

# **list_inventory_supplier_price_list**
> GetPriceListResponse list_inventory_supplier_price_list(get_price_list_request, timeout=timeout)

Get supplier price list

Gets a supplier's full price list. The counteragent must be a supplier. Returns the currently active price list

### Example

* Bearer Authentication (BearerAuth):

```python
import iikocloud_client
from iikocloud_client.models.get_price_list_request import GetPriceListRequest
from iikocloud_client.models.get_price_list_response import GetPriceListResponse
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
    api_instance = iikocloud_client.InventoryCounteragentsApi(api_client)
    get_price_list_request = iikocloud_client.GetPriceListRequest() # GetPriceListRequest | Request parameters
    timeout = 56 # int | Default: <code>15</code></br> Example: <code>10</code></br> Timeout in seconds.  (optional)

    try:
        # Get supplier price list
        api_response = await api_instance.list_inventory_supplier_price_list(get_price_list_request, timeout=timeout)
        print("The response of InventoryCounteragentsApi->list_inventory_supplier_price_list:\n")
        pprint(api_response)
    except Exception as e:
        print("Exception when calling InventoryCounteragentsApi->list_inventory_supplier_price_list: %s\n" % e)
```



### Parameters


Name | Type | Description  | Notes
------------- | ------------- | ------------- | -------------
 **get_price_list_request** | [**GetPriceListRequest**](GetPriceListRequest.md)| Request parameters | 
 **timeout** | **int**| Default: &lt;code&gt;15&lt;/code&gt;&lt;/br&gt; Example: &lt;code&gt;10&lt;/code&gt;&lt;/br&gt; Timeout in seconds.  | [optional] 

### Return type

[**GetPriceListResponse**](GetPriceListResponse.md)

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
**403** | Access forbidden |  -  |
**404** | Counteragent not found |  -  |
**405** | Method not allowed |  -  |
**429** | Too many requests |  -  |
**500** | Internal server error |  -  |

[[Back to top]](#) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to Model list]](../README.md#documentation-for-models) [[Back to README]](../README.md)

# **update_inventory_counteragent**
> SaveCounteragentResponse update_inventory_counteragent(update_counteragent_request, timeout=timeout)

Update counteragent

Updates the details of an existing counteragent. Passed fields replace current values, omitted fields are kept, an empty field value clears it

### Example

* Bearer Authentication (BearerAuth):

```python
import iikocloud_client
from iikocloud_client.models.save_counteragent_response import SaveCounteragentResponse
from iikocloud_client.models.update_counteragent_request import UpdateCounteragentRequest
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
    api_instance = iikocloud_client.InventoryCounteragentsApi(api_client)
    update_counteragent_request = iikocloud_client.UpdateCounteragentRequest() # UpdateCounteragentRequest | Request parameters
    timeout = 56 # int | Default: <code>15</code></br> Example: <code>10</code></br> Timeout in seconds.  (optional)

    try:
        # Update counteragent
        api_response = await api_instance.update_inventory_counteragent(update_counteragent_request, timeout=timeout)
        print("The response of InventoryCounteragentsApi->update_inventory_counteragent:\n")
        pprint(api_response)
    except Exception as e:
        print("Exception when calling InventoryCounteragentsApi->update_inventory_counteragent: %s\n" % e)
```



### Parameters


Name | Type | Description  | Notes
------------- | ------------- | ------------- | -------------
 **update_counteragent_request** | [**UpdateCounteragentRequest**](UpdateCounteragentRequest.md)| Request parameters | 
 **timeout** | **int**| Default: &lt;code&gt;15&lt;/code&gt;&lt;/br&gt; Example: &lt;code&gt;10&lt;/code&gt;&lt;/br&gt; Timeout in seconds.  | [optional] 

### Return type

[**SaveCounteragentResponse**](SaveCounteragentResponse.md)

### Authorization

[BearerAuth](../README.md#BearerAuth)

### HTTP request headers

 - **Content-Type**: application/json
 - **Accept**: application/json

### HTTP response details

| Status code | Description | Response headers |
|-------------|-------------|------------------|
**200** | Counteragent updated |  -  |
**400** | Invalid input data |  -  |
**401** | Unauthorized |  -  |
**403** | Access forbidden |  -  |
**404** | Counteragent not found |  -  |
**405** | Method not allowed |  -  |
**409** | A counteragent with the same unique requisites (code, GLN, INN, name) already exists |  -  |
**429** | Too many requests |  -  |
**500** | Internal server error |  -  |
**502** | Internal API server error |  -  |

[[Back to top]](#) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to Model list]](../README.md#documentation-for-models) [[Back to README]](../README.md)

# **update_inventory_supplier_price_list**
> SupplierPriceListSaveResponse update_inventory_supplier_price_list(supplier_price_list_update_request, timeout=timeout)

Update a supplier price list

Overwrites the items of an existing supplier price list. The price list is identified by the pair «identifier + start date»: to move the start date, delete the price list and create a new one

### Example

* Bearer Authentication (BearerAuth):

```python
import iikocloud_client
from iikocloud_client.models.supplier_price_list_save_response import SupplierPriceListSaveResponse
from iikocloud_client.models.supplier_price_list_update_request import SupplierPriceListUpdateRequest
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
    api_instance = iikocloud_client.InventoryCounteragentsApi(api_client)
    supplier_price_list_update_request = iikocloud_client.SupplierPriceListUpdateRequest() # SupplierPriceListUpdateRequest | Request parameters
    timeout = 56 # int | Default: <code>15</code></br> Example: <code>10</code></br> Timeout in seconds.  (optional)

    try:
        # Update a supplier price list
        api_response = await api_instance.update_inventory_supplier_price_list(supplier_price_list_update_request, timeout=timeout)
        print("The response of InventoryCounteragentsApi->update_inventory_supplier_price_list:\n")
        pprint(api_response)
    except Exception as e:
        print("Exception when calling InventoryCounteragentsApi->update_inventory_supplier_price_list: %s\n" % e)
```



### Parameters


Name | Type | Description  | Notes
------------- | ------------- | ------------- | -------------
 **supplier_price_list_update_request** | [**SupplierPriceListUpdateRequest**](SupplierPriceListUpdateRequest.md)| Request parameters | 
 **timeout** | **int**| Default: &lt;code&gt;15&lt;/code&gt;&lt;/br&gt; Example: &lt;code&gt;10&lt;/code&gt;&lt;/br&gt; Timeout in seconds.  | [optional] 

### Return type

[**SupplierPriceListSaveResponse**](SupplierPriceListSaveResponse.md)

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

