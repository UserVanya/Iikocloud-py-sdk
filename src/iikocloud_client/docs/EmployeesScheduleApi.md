# iikocloud_client.EmployeesScheduleApi

All URIs are relative to *https://api-ru.iiko.services*

Method | HTTP request | Description
------------- | ------------- | -------------
[**create_employee_schedule**](EmployeesScheduleApi.md#create_employee_schedule) | **POST** /api/employees/v1/schedule/create | Create schedule
[**delete_employee_schedule**](EmployeesScheduleApi.md#delete_employee_schedule) | **POST** /api/employees/v1/schedule/delete | Delete schedule
[**list_employee_schedule_types**](EmployeesScheduleApi.md#list_employee_schedule_types) | **POST** /api/employees/v1/schedule/schedule_types/list | List schedule types
[**list_employee_schedules**](EmployeesScheduleApi.md#list_employee_schedules) | **POST** /api/employees/v1/schedule/list | List employee schedules
[**update_employee_schedule**](EmployeesScheduleApi.md#update_employee_schedule) | **POST** /api/employees/v1/schedule/update | Update schedule


# **create_employee_schedule**
> ScheduleResponse create_employee_schedule(schedule_create_request, timeout=timeout)

Create schedule

Creates a schedule. `scheduleTypeId` is required; if `roleId` is omitted, the employee's main role is used. Dates are rounded to a minute.

### Example

* Bearer Authentication (BearerAuth):

```python
import iikocloud_client
from iikocloud_client.models.schedule_create_request import ScheduleCreateRequest
from iikocloud_client.models.schedule_response import ScheduleResponse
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
    api_instance = iikocloud_client.EmployeesScheduleApi(api_client)
    schedule_create_request = iikocloud_client.ScheduleCreateRequest() # ScheduleCreateRequest | Request parameters
    timeout = 56 # int | Default: <code>15</code></br> Example: <code>10</code></br> Timeout in seconds.  (optional)

    try:
        # Create schedule
        api_response = await api_instance.create_employee_schedule(schedule_create_request, timeout=timeout)
        print("The response of EmployeesScheduleApi->create_employee_schedule:\n")
        pprint(api_response)
    except Exception as e:
        print("Exception when calling EmployeesScheduleApi->create_employee_schedule: %s\n" % e)
```



### Parameters


Name | Type | Description  | Notes
------------- | ------------- | ------------- | -------------
 **schedule_create_request** | [**ScheduleCreateRequest**](ScheduleCreateRequest.md)| Request parameters | 
 **timeout** | **int**| Default: &lt;code&gt;15&lt;/code&gt;&lt;/br&gt; Example: &lt;code&gt;10&lt;/code&gt;&lt;/br&gt; Timeout in seconds.  | [optional] 

### Return type

[**ScheduleResponse**](ScheduleResponse.md)

### Authorization

[BearerAuth](../README.md#BearerAuth)

### HTTP request headers

 - **Content-Type**: application/json
 - **Accept**: application/json

### HTTP response details

| Status code | Description | Response headers |
|-------------|-------------|------------------|
**200** | Successful response |  -  |
**400** | Bad request |  -  |
**401** | Unauthorized |  -  |
**403** | Forbidden |  -  |
**404** | Not found |  -  |
**409** | Conflict |  -  |
**422** | Unprocessable entity |  -  |
**429** | Too many requests |  -  |
**500** | Internal server error |  -  |
**502** | Bad gateway |  -  |

[[Back to top]](#) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to Model list]](../README.md#documentation-for-models) [[Back to README]](../README.md)

# **delete_employee_schedule**
> ScheduleDeleteResponse delete_employee_schedule(schedule_delete_request, timeout=timeout)

Delete schedule

Irreversibly deletes a schedule

### Example

* Bearer Authentication (BearerAuth):

```python
import iikocloud_client
from iikocloud_client.models.schedule_delete_request import ScheduleDeleteRequest
from iikocloud_client.models.schedule_delete_response import ScheduleDeleteResponse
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
    api_instance = iikocloud_client.EmployeesScheduleApi(api_client)
    schedule_delete_request = iikocloud_client.ScheduleDeleteRequest() # ScheduleDeleteRequest | Request parameters
    timeout = 56 # int | Default: <code>15</code></br> Example: <code>10</code></br> Timeout in seconds.  (optional)

    try:
        # Delete schedule
        api_response = await api_instance.delete_employee_schedule(schedule_delete_request, timeout=timeout)
        print("The response of EmployeesScheduleApi->delete_employee_schedule:\n")
        pprint(api_response)
    except Exception as e:
        print("Exception when calling EmployeesScheduleApi->delete_employee_schedule: %s\n" % e)
```



### Parameters


Name | Type | Description  | Notes
------------- | ------------- | ------------- | -------------
 **schedule_delete_request** | [**ScheduleDeleteRequest**](ScheduleDeleteRequest.md)| Request parameters | 
 **timeout** | **int**| Default: &lt;code&gt;15&lt;/code&gt;&lt;/br&gt; Example: &lt;code&gt;10&lt;/code&gt;&lt;/br&gt; Timeout in seconds.  | [optional] 

### Return type

[**ScheduleDeleteResponse**](ScheduleDeleteResponse.md)

### Authorization

[BearerAuth](../README.md#BearerAuth)

### HTTP request headers

 - **Content-Type**: application/json
 - **Accept**: application/json

### HTTP response details

| Status code | Description | Response headers |
|-------------|-------------|------------------|
**200** | Successful response |  -  |
**400** | Bad request |  -  |
**401** | Unauthorized |  -  |
**403** | Forbidden |  -  |
**404** | Not found |  -  |
**409** | Conflict |  -  |
**422** | Unprocessable entity |  -  |
**429** | Too many requests |  -  |
**500** | Internal server error |  -  |
**502** | Bad gateway |  -  |

[[Back to top]](#) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to Model list]](../README.md#documentation-for-models) [[Back to README]](../README.md)

# **list_employee_schedule_types**
> EmployeeScheduleTypeListResponse list_employee_schedule_types(employee_schedule_type_list_request, timeout=timeout)

List schedule types

Returns the schedule type catalog (non-deleted only)

### Example

* Bearer Authentication (BearerAuth):

```python
import iikocloud_client
from iikocloud_client.models.employee_schedule_type_list_request import EmployeeScheduleTypeListRequest
from iikocloud_client.models.employee_schedule_type_list_response import EmployeeScheduleTypeListResponse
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
    api_instance = iikocloud_client.EmployeesScheduleApi(api_client)
    employee_schedule_type_list_request = iikocloud_client.EmployeeScheduleTypeListRequest() # EmployeeScheduleTypeListRequest | Request parameters
    timeout = 56 # int | Default: <code>15</code></br> Example: <code>10</code></br> Timeout in seconds.  (optional)

    try:
        # List schedule types
        api_response = await api_instance.list_employee_schedule_types(employee_schedule_type_list_request, timeout=timeout)
        print("The response of EmployeesScheduleApi->list_employee_schedule_types:\n")
        pprint(api_response)
    except Exception as e:
        print("Exception when calling EmployeesScheduleApi->list_employee_schedule_types: %s\n" % e)
```



### Parameters


Name | Type | Description  | Notes
------------- | ------------- | ------------- | -------------
 **employee_schedule_type_list_request** | [**EmployeeScheduleTypeListRequest**](EmployeeScheduleTypeListRequest.md)| Request parameters | 
 **timeout** | **int**| Default: &lt;code&gt;15&lt;/code&gt;&lt;/br&gt; Example: &lt;code&gt;10&lt;/code&gt;&lt;/br&gt; Timeout in seconds.  | [optional] 

### Return type

[**EmployeeScheduleTypeListResponse**](EmployeeScheduleTypeListResponse.md)

### Authorization

[BearerAuth](../README.md#BearerAuth)

### HTTP request headers

 - **Content-Type**: application/json
 - **Accept**: application/json

### HTTP response details

| Status code | Description | Response headers |
|-------------|-------------|------------------|
**200** | Successful response |  -  |
**400** | Bad request |  -  |
**401** | Unauthorized |  -  |
**403** | Forbidden |  -  |
**404** | Not found |  -  |
**429** | Too many requests |  -  |
**500** | Internal server error |  -  |
**502** | Bad gateway |  -  |

[[Back to top]](#) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to Model list]](../README.md#documentation-for-models) [[Back to README]](../README.md)

# **list_employee_schedules**
> ScheduleListResponse list_employee_schedules(schedule_list_request, timeout=timeout)

List employee schedules

Returns schedules intersecting the period. `dateFrom` and `dateTo` are inclusive boundaries (unlike `availability/list`).

### Example

* Bearer Authentication (BearerAuth):

```python
import iikocloud_client
from iikocloud_client.models.schedule_list_request import ScheduleListRequest
from iikocloud_client.models.schedule_list_response import ScheduleListResponse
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
    api_instance = iikocloud_client.EmployeesScheduleApi(api_client)
    schedule_list_request = iikocloud_client.ScheduleListRequest() # ScheduleListRequest | Request parameters
    timeout = 56 # int | Default: <code>15</code></br> Example: <code>10</code></br> Timeout in seconds.  (optional)

    try:
        # List employee schedules
        api_response = await api_instance.list_employee_schedules(schedule_list_request, timeout=timeout)
        print("The response of EmployeesScheduleApi->list_employee_schedules:\n")
        pprint(api_response)
    except Exception as e:
        print("Exception when calling EmployeesScheduleApi->list_employee_schedules: %s\n" % e)
```



### Parameters


Name | Type | Description  | Notes
------------- | ------------- | ------------- | -------------
 **schedule_list_request** | [**ScheduleListRequest**](ScheduleListRequest.md)| Request parameters | 
 **timeout** | **int**| Default: &lt;code&gt;15&lt;/code&gt;&lt;/br&gt; Example: &lt;code&gt;10&lt;/code&gt;&lt;/br&gt; Timeout in seconds.  | [optional] 

### Return type

[**ScheduleListResponse**](ScheduleListResponse.md)

### Authorization

[BearerAuth](../README.md#BearerAuth)

### HTTP request headers

 - **Content-Type**: application/json
 - **Accept**: application/json

### HTTP response details

| Status code | Description | Response headers |
|-------------|-------------|------------------|
**200** | Successful response |  -  |
**400** | Bad request |  -  |
**401** | Unauthorized |  -  |
**403** | Forbidden |  -  |
**404** | Not found |  -  |
**409** | Conflict |  -  |
**429** | Too many requests |  -  |
**500** | Internal server error |  -  |
**502** | Bad gateway |  -  |

[[Back to top]](#) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to Model list]](../README.md#documentation-for-models) [[Back to README]](../README.md)

# **update_employee_schedule**
> ScheduleResponse update_employee_schedule(schedule_update_request, timeout=timeout)

Update schedule

Partially updates a schedule. RMS recreates the schedule, so the `id` in the response may differ from the requested one — use the `id` from the response.

### Example

* Bearer Authentication (BearerAuth):

```python
import iikocloud_client
from iikocloud_client.models.schedule_response import ScheduleResponse
from iikocloud_client.models.schedule_update_request import ScheduleUpdateRequest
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
    api_instance = iikocloud_client.EmployeesScheduleApi(api_client)
    schedule_update_request = iikocloud_client.ScheduleUpdateRequest() # ScheduleUpdateRequest | Request parameters
    timeout = 56 # int | Default: <code>15</code></br> Example: <code>10</code></br> Timeout in seconds.  (optional)

    try:
        # Update schedule
        api_response = await api_instance.update_employee_schedule(schedule_update_request, timeout=timeout)
        print("The response of EmployeesScheduleApi->update_employee_schedule:\n")
        pprint(api_response)
    except Exception as e:
        print("Exception when calling EmployeesScheduleApi->update_employee_schedule: %s\n" % e)
```



### Parameters


Name | Type | Description  | Notes
------------- | ------------- | ------------- | -------------
 **schedule_update_request** | [**ScheduleUpdateRequest**](ScheduleUpdateRequest.md)| Request parameters | 
 **timeout** | **int**| Default: &lt;code&gt;15&lt;/code&gt;&lt;/br&gt; Example: &lt;code&gt;10&lt;/code&gt;&lt;/br&gt; Timeout in seconds.  | [optional] 

### Return type

[**ScheduleResponse**](ScheduleResponse.md)

### Authorization

[BearerAuth](../README.md#BearerAuth)

### HTTP request headers

 - **Content-Type**: application/json
 - **Accept**: application/json

### HTTP response details

| Status code | Description | Response headers |
|-------------|-------------|------------------|
**200** | Successful response |  -  |
**400** | Bad request |  -  |
**401** | Unauthorized |  -  |
**403** | Forbidden |  -  |
**404** | Not found |  -  |
**409** | Conflict |  -  |
**422** | Unprocessable entity |  -  |
**429** | Too many requests |  -  |
**500** | Internal server error |  -  |
**502** | Bad gateway |  -  |

[[Back to top]](#) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to Model list]](../README.md#documentation-for-models) [[Back to README]](../README.md)

