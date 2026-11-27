# iikocloud_client.PublicApiPurchasingOrderApi

All URIs are relative to *https://api-ru.iiko.services*

Method | HTTP request | Description
------------- | ------------- | -------------
[**add_purchasing_order_product**](PublicApiPurchasingOrderApi.md#add_purchasing_order_product) | **POST** /api/purchasing/v1/orders/products/add | Add products
[**create_purchasing_order**](PublicApiPurchasingOrderApi.md#create_purchasing_order) | **POST** /api/purchasing/v1/orders/create | Create order
[**get_purchasing_order**](PublicApiPurchasingOrderApi.md#get_purchasing_order) | **POST** /api/purchasing/v1/orders/get | Get order
[**get_purchasing_order_task_status**](PublicApiPurchasingOrderApi.md#get_purchasing_order_task_status) | **POST** /api/purchasing/v1/orders/task_status | Task status
[**list_purchasing_orders**](PublicApiPurchasingOrderApi.md#list_purchasing_orders) | **POST** /api/purchasing/v1/orders/list | Orders list
[**select_purchasing_order_supplier**](PublicApiPurchasingOrderApi.md#select_purchasing_order_supplier) | **POST** /api/purchasing/v1/orders/supplier/select | Select supplier
[**select_purchasing_order_units**](PublicApiPurchasingOrderApi.md#select_purchasing_order_units) | **POST** /api/purchasing/v1/orders/units/select | Select units


# **add_purchasing_order_product**
> CreateOrderResponse add_purchasing_order_product(order_products_add_request)

Add products

Add products to an order

### Example

* Bearer Authentication (BearerAuth):

```python
import iikocloud_client
from iikocloud_client.models.create_order_response import CreateOrderResponse
from iikocloud_client.models.order_products_add_request import OrderProductsAddRequest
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
    api_instance = iikocloud_client.PublicApiPurchasingOrderApi(api_client)
    order_products_add_request = iikocloud_client.OrderProductsAddRequest() # OrderProductsAddRequest | Order ID and product list

    try:
        # Add products
        api_response = await api_instance.add_purchasing_order_product(order_products_add_request)
        print("The response of PublicApiPurchasingOrderApi->add_purchasing_order_product:\n")
        pprint(api_response)
    except Exception as e:
        print("Exception when calling PublicApiPurchasingOrderApi->add_purchasing_order_product: %s\n" % e)
```



### Parameters


Name | Type | Description  | Notes
------------- | ------------- | ------------- | -------------
 **order_products_add_request** | [**OrderProductsAddRequest**](OrderProductsAddRequest.md)| Order ID and product list | 

### Return type

[**CreateOrderResponse**](CreateOrderResponse.md)

### Authorization

[BearerAuth](../README.md#BearerAuth)

### HTTP request headers

 - **Content-Type**: application/json
 - **Accept**: application/json

### HTTP response details

| Status code | Description | Response headers |
|-------------|-------------|------------------|
**200** | OK |  -  |
**400** | Bad Request |  -  |
**403** | Forbidden |  -  |
**429** | Too Many Requests |  -  |
**500** | Internal Server Error |  -  |

[[Back to top]](#) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to Model list]](../README.md#documentation-for-models) [[Back to README]](../README.md)

# **create_purchasing_order**
> CreateOrderResponse create_purchasing_order(purchasing_create_order_request)

Create order

Create a new order with workflow

### Example

* Bearer Authentication (BearerAuth):

```python
import iikocloud_client
from iikocloud_client.models.create_order_response import CreateOrderResponse
from iikocloud_client.models.purchasing_create_order_request import PurchasingCreateOrderRequest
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
    api_instance = iikocloud_client.PublicApiPurchasingOrderApi(api_client)
    purchasing_create_order_request = iikocloud_client.PurchasingCreateOrderRequest() # PurchasingCreateOrderRequest | Parameters of the order being created

    try:
        # Create order
        api_response = await api_instance.create_purchasing_order(purchasing_create_order_request)
        print("The response of PublicApiPurchasingOrderApi->create_purchasing_order:\n")
        pprint(api_response)
    except Exception as e:
        print("Exception when calling PublicApiPurchasingOrderApi->create_purchasing_order: %s\n" % e)
```



### Parameters


Name | Type | Description  | Notes
------------- | ------------- | ------------- | -------------
 **purchasing_create_order_request** | [**PurchasingCreateOrderRequest**](PurchasingCreateOrderRequest.md)| Parameters of the order being created | 

### Return type

[**CreateOrderResponse**](CreateOrderResponse.md)

### Authorization

[BearerAuth](../README.md#BearerAuth)

### HTTP request headers

 - **Content-Type**: application/json
 - **Accept**: application/json

### HTTP response details

| Status code | Description | Response headers |
|-------------|-------------|------------------|
**200** | OK |  -  |
**400** | Bad Request |  -  |
**403** | Forbidden |  -  |
**429** | Too Many Requests |  -  |
**500** | Internal Server Error |  -  |

[[Back to top]](#) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to Model list]](../README.md#documentation-for-models) [[Back to README]](../README.md)

# **get_purchasing_order**
> Order get_purchasing_order(order_get_request)

Get order

Retrieve an order by ID and store

### Example

* Bearer Authentication (BearerAuth):

```python
import iikocloud_client
from iikocloud_client.models.order import Order
from iikocloud_client.models.order_get_request import OrderGetRequest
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
    api_instance = iikocloud_client.PublicApiPurchasingOrderApi(api_client)
    order_get_request = iikocloud_client.OrderGetRequest() # OrderGetRequest | Order ID and store ID

    try:
        # Get order
        api_response = await api_instance.get_purchasing_order(order_get_request)
        print("The response of PublicApiPurchasingOrderApi->get_purchasing_order:\n")
        pprint(api_response)
    except Exception as e:
        print("Exception when calling PublicApiPurchasingOrderApi->get_purchasing_order: %s\n" % e)
```



### Parameters


Name | Type | Description  | Notes
------------- | ------------- | ------------- | -------------
 **order_get_request** | [**OrderGetRequest**](OrderGetRequest.md)| Order ID and store ID | 

### Return type

[**Order**](Order.md)

### Authorization

[BearerAuth](../README.md#BearerAuth)

### HTTP request headers

 - **Content-Type**: application/json
 - **Accept**: application/json

### HTTP response details

| Status code | Description | Response headers |
|-------------|-------------|------------------|
**200** | OK |  -  |
**400** | Bad Request |  -  |
**403** | Forbidden |  -  |
**404** | Not Found |  -  |
**429** | Too Many Requests |  -  |
**500** | Internal Server Error |  -  |

[[Back to top]](#) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to Model list]](../README.md#documentation-for-models) [[Back to README]](../README.md)

# **get_purchasing_order_task_status**
> TaskStatusResponse get_purchasing_order_task_status(task_status_request)

Task status

Get order creation task status

### Example

* Bearer Authentication (BearerAuth):

```python
import iikocloud_client
from iikocloud_client.models.task_status_request import TaskStatusRequest
from iikocloud_client.models.task_status_response import TaskStatusResponse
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
    api_instance = iikocloud_client.PublicApiPurchasingOrderApi(api_client)
    task_status_request = iikocloud_client.TaskStatusRequest() # TaskStatusRequest | Task ID

    try:
        # Task status
        api_response = await api_instance.get_purchasing_order_task_status(task_status_request)
        print("The response of PublicApiPurchasingOrderApi->get_purchasing_order_task_status:\n")
        pprint(api_response)
    except Exception as e:
        print("Exception when calling PublicApiPurchasingOrderApi->get_purchasing_order_task_status: %s\n" % e)
```



### Parameters


Name | Type | Description  | Notes
------------- | ------------- | ------------- | -------------
 **task_status_request** | [**TaskStatusRequest**](TaskStatusRequest.md)| Task ID | 

### Return type

[**TaskStatusResponse**](TaskStatusResponse.md)

### Authorization

[BearerAuth](../README.md#BearerAuth)

### HTTP request headers

 - **Content-Type**: application/json
 - **Accept**: application/json

### HTTP response details

| Status code | Description | Response headers |
|-------------|-------------|------------------|
**200** | OK |  -  |
**400** | Bad Request |  -  |
**403** | Forbidden |  -  |
**429** | Too Many Requests |  -  |
**500** | Internal Server Error |  -  |

[[Back to top]](#) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to Model list]](../README.md#documentation-for-models) [[Back to README]](../README.md)

# **list_purchasing_orders**
> OrderListResponse list_purchasing_orders(order_list_request)

Orders list

List of orders for a specific store

### Example

* Bearer Authentication (BearerAuth):

```python
import iikocloud_client
from iikocloud_client.models.order_list_request import OrderListRequest
from iikocloud_client.models.order_list_response import OrderListResponse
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
    api_instance = iikocloud_client.PublicApiPurchasingOrderApi(api_client)
    order_list_request = iikocloud_client.OrderListRequest() # OrderListRequest | Orders list filters and pagination

    try:
        # Orders list
        api_response = await api_instance.list_purchasing_orders(order_list_request)
        print("The response of PublicApiPurchasingOrderApi->list_purchasing_orders:\n")
        pprint(api_response)
    except Exception as e:
        print("Exception when calling PublicApiPurchasingOrderApi->list_purchasing_orders: %s\n" % e)
```



### Parameters


Name | Type | Description  | Notes
------------- | ------------- | ------------- | -------------
 **order_list_request** | [**OrderListRequest**](OrderListRequest.md)| Orders list filters and pagination | 

### Return type

[**OrderListResponse**](OrderListResponse.md)

### Authorization

[BearerAuth](../README.md#BearerAuth)

### HTTP request headers

 - **Content-Type**: application/json
 - **Accept**: application/json

### HTTP response details

| Status code | Description | Response headers |
|-------------|-------------|------------------|
**200** | OK |  -  |
**400** | Bad Request |  -  |
**403** | Forbidden |  -  |
**429** | Too Many Requests |  -  |
**500** | Internal Server Error |  -  |

[[Back to top]](#) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to Model list]](../README.md#documentation-for-models) [[Back to README]](../README.md)

# **select_purchasing_order_supplier**
> CreateOrderResponse select_purchasing_order_supplier(order_supplier_select_request)

Select supplier

Select a supplier for an order

### Example

* Bearer Authentication (BearerAuth):

```python
import iikocloud_client
from iikocloud_client.models.create_order_response import CreateOrderResponse
from iikocloud_client.models.order_supplier_select_request import OrderSupplierSelectRequest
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
    api_instance = iikocloud_client.PublicApiPurchasingOrderApi(api_client)
    order_supplier_select_request = iikocloud_client.OrderSupplierSelectRequest() # OrderSupplierSelectRequest | Order ID and supplier ID

    try:
        # Select supplier
        api_response = await api_instance.select_purchasing_order_supplier(order_supplier_select_request)
        print("The response of PublicApiPurchasingOrderApi->select_purchasing_order_supplier:\n")
        pprint(api_response)
    except Exception as e:
        print("Exception when calling PublicApiPurchasingOrderApi->select_purchasing_order_supplier: %s\n" % e)
```



### Parameters


Name | Type | Description  | Notes
------------- | ------------- | ------------- | -------------
 **order_supplier_select_request** | [**OrderSupplierSelectRequest**](OrderSupplierSelectRequest.md)| Order ID and supplier ID | 

### Return type

[**CreateOrderResponse**](CreateOrderResponse.md)

### Authorization

[BearerAuth](../README.md#BearerAuth)

### HTTP request headers

 - **Content-Type**: application/json
 - **Accept**: application/json

### HTTP response details

| Status code | Description | Response headers |
|-------------|-------------|------------------|
**200** | OK |  -  |
**400** | Bad Request |  -  |
**403** | Forbidden |  -  |
**429** | Too Many Requests |  -  |
**500** | Internal Server Error |  -  |

[[Back to top]](#) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to Model list]](../README.md#documentation-for-models) [[Back to README]](../README.md)

# **select_purchasing_order_units**
> CreateOrderResponse select_purchasing_order_units(order_units_select_request)

Select units

Select units and quantities for order products

### Example

* Bearer Authentication (BearerAuth):

```python
import iikocloud_client
from iikocloud_client.models.create_order_response import CreateOrderResponse
from iikocloud_client.models.order_units_select_request import OrderUnitsSelectRequest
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
    api_instance = iikocloud_client.PublicApiPurchasingOrderApi(api_client)
    order_units_select_request = iikocloud_client.OrderUnitsSelectRequest() # OrderUnitsSelectRequest | Order ID and product units

    try:
        # Select units
        api_response = await api_instance.select_purchasing_order_units(order_units_select_request)
        print("The response of PublicApiPurchasingOrderApi->select_purchasing_order_units:\n")
        pprint(api_response)
    except Exception as e:
        print("Exception when calling PublicApiPurchasingOrderApi->select_purchasing_order_units: %s\n" % e)
```



### Parameters


Name | Type | Description  | Notes
------------- | ------------- | ------------- | -------------
 **order_units_select_request** | [**OrderUnitsSelectRequest**](OrderUnitsSelectRequest.md)| Order ID and product units | 

### Return type

[**CreateOrderResponse**](CreateOrderResponse.md)

### Authorization

[BearerAuth](../README.md#BearerAuth)

### HTTP request headers

 - **Content-Type**: application/json
 - **Accept**: application/json

### HTTP response details

| Status code | Description | Response headers |
|-------------|-------------|------------------|
**200** | OK |  -  |
**400** | Bad Request |  -  |
**403** | Forbidden |  -  |
**429** | Too Many Requests |  -  |
**500** | Internal Server Error |  -  |

[[Back to top]](#) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to Model list]](../README.md#documentation-for-models) [[Back to README]](../README.md)

