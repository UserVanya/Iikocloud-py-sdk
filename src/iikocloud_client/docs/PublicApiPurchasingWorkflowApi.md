# iikocloud_client.PublicApiPurchasingWorkflowApi

All URIs are relative to *https://api-ru.iiko.services*

Method | HTTP request | Description
------------- | ------------- | -------------
[**activate_purchasing_workflow**](PublicApiPurchasingWorkflowApi.md#activate_purchasing_workflow) | **POST** /api/purchasing/v1/workflows/activate | Workflow activation
[**deactivate_purchasing_workflow**](PublicApiPurchasingWorkflowApi.md#deactivate_purchasing_workflow) | **POST** /api/purchasing/v1/workflows/deactivate | Workflow deactivation
[**get_purchasing_workflow**](PublicApiPurchasingWorkflowApi.md#get_purchasing_workflow) | **POST** /api/purchasing/v1/workflows/get | Get workflow
[**list_purchasing_workflows**](PublicApiPurchasingWorkflowApi.md#list_purchasing_workflows) | **POST** /api/purchasing/v1/workflows/list | Workflow list


# **activate_purchasing_workflow**
> WorkflowStatusToggleResponse activate_purchasing_workflow(workflow_toggle_request)

Workflow activation

Activate a workflow by ID

### Example

* Bearer Authentication (BearerAuth):

```python
import iikocloud_client
from iikocloud_client.models.workflow_status_toggle_response import WorkflowStatusToggleResponse
from iikocloud_client.models.workflow_toggle_request import WorkflowToggleRequest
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
    api_instance = iikocloud_client.PublicApiPurchasingWorkflowApi(api_client)
    workflow_toggle_request = iikocloud_client.WorkflowToggleRequest() # WorkflowToggleRequest | ID of the workflow to activate

    try:
        # Workflow activation
        api_response = await api_instance.activate_purchasing_workflow(workflow_toggle_request)
        print("The response of PublicApiPurchasingWorkflowApi->activate_purchasing_workflow:\n")
        pprint(api_response)
    except Exception as e:
        print("Exception when calling PublicApiPurchasingWorkflowApi->activate_purchasing_workflow: %s\n" % e)
```



### Parameters


Name | Type | Description  | Notes
------------- | ------------- | ------------- | -------------
 **workflow_toggle_request** | [**WorkflowToggleRequest**](WorkflowToggleRequest.md)| ID of the workflow to activate | 

### Return type

[**WorkflowStatusToggleResponse**](WorkflowStatusToggleResponse.md)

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
**429** | Too Many Requests |  -  |
**500** | Internal Server Error |  -  |

[[Back to top]](#) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to Model list]](../README.md#documentation-for-models) [[Back to README]](../README.md)

# **deactivate_purchasing_workflow**
> WorkflowStatusToggleResponse deactivate_purchasing_workflow(workflow_toggle_request)

Workflow deactivation

Deactivate a workflow by ID

### Example

* Bearer Authentication (BearerAuth):

```python
import iikocloud_client
from iikocloud_client.models.workflow_status_toggle_response import WorkflowStatusToggleResponse
from iikocloud_client.models.workflow_toggle_request import WorkflowToggleRequest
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
    api_instance = iikocloud_client.PublicApiPurchasingWorkflowApi(api_client)
    workflow_toggle_request = iikocloud_client.WorkflowToggleRequest() # WorkflowToggleRequest | ID of the workflow to deactivate

    try:
        # Workflow deactivation
        api_response = await api_instance.deactivate_purchasing_workflow(workflow_toggle_request)
        print("The response of PublicApiPurchasingWorkflowApi->deactivate_purchasing_workflow:\n")
        pprint(api_response)
    except Exception as e:
        print("Exception when calling PublicApiPurchasingWorkflowApi->deactivate_purchasing_workflow: %s\n" % e)
```



### Parameters


Name | Type | Description  | Notes
------------- | ------------- | ------------- | -------------
 **workflow_toggle_request** | [**WorkflowToggleRequest**](WorkflowToggleRequest.md)| ID of the workflow to deactivate | 

### Return type

[**WorkflowStatusToggleResponse**](WorkflowStatusToggleResponse.md)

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
**429** | Too Many Requests |  -  |
**500** | Internal Server Error |  -  |

[[Back to top]](#) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to Model list]](../README.md#documentation-for-models) [[Back to README]](../README.md)

# **get_purchasing_workflow**
> Workflow get_purchasing_workflow(workflow_get_request)

Get workflow

Retrieve a workflow by ID

### Example

* Bearer Authentication (BearerAuth):

```python
import iikocloud_client
from iikocloud_client.models.workflow import Workflow
from iikocloud_client.models.workflow_get_request import WorkflowGetRequest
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
    api_instance = iikocloud_client.PublicApiPurchasingWorkflowApi(api_client)
    workflow_get_request = iikocloud_client.WorkflowGetRequest() # WorkflowGetRequest | Workflow ID

    try:
        # Get workflow
        api_response = await api_instance.get_purchasing_workflow(workflow_get_request)
        print("The response of PublicApiPurchasingWorkflowApi->get_purchasing_workflow:\n")
        pprint(api_response)
    except Exception as e:
        print("Exception when calling PublicApiPurchasingWorkflowApi->get_purchasing_workflow: %s\n" % e)
```



### Parameters


Name | Type | Description  | Notes
------------- | ------------- | ------------- | -------------
 **workflow_get_request** | [**WorkflowGetRequest**](WorkflowGetRequest.md)| Workflow ID | 

### Return type

[**Workflow**](Workflow.md)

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
**404** | Not Found |  -  |
**429** | Too Many Requests |  -  |
**500** | Internal Server Error |  -  |

[[Back to top]](#) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to Model list]](../README.md#documentation-for-models) [[Back to README]](../README.md)

# **list_purchasing_workflows**
> WorkflowListResponse list_purchasing_workflows(workflow_list_request)

Workflow list

Retrieve the list of workflows

### Example

* Bearer Authentication (BearerAuth):

```python
import iikocloud_client
from iikocloud_client.models.workflow_list_request import WorkflowListRequest
from iikocloud_client.models.workflow_list_response import WorkflowListResponse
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
    api_instance = iikocloud_client.PublicApiPurchasingWorkflowApi(api_client)
    workflow_list_request = iikocloud_client.WorkflowListRequest() # WorkflowListRequest | Workflow list pagination

    try:
        # Workflow list
        api_response = await api_instance.list_purchasing_workflows(workflow_list_request)
        print("The response of PublicApiPurchasingWorkflowApi->list_purchasing_workflows:\n")
        pprint(api_response)
    except Exception as e:
        print("Exception when calling PublicApiPurchasingWorkflowApi->list_purchasing_workflows: %s\n" % e)
```



### Parameters


Name | Type | Description  | Notes
------------- | ------------- | ------------- | -------------
 **workflow_list_request** | [**WorkflowListRequest**](WorkflowListRequest.md)| Workflow list pagination | 

### Return type

[**WorkflowListResponse**](WorkflowListResponse.md)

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
**429** | Too Many Requests |  -  |
**500** | Internal Server Error |  -  |

[[Back to top]](#) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to Model list]](../README.md#documentation-for-models) [[Back to README]](../README.md)

