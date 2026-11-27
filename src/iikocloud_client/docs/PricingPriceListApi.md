# iikocloud_client.PricingPriceListApi

All URIs are relative to *https://api-ru.iiko.services*

Method | HTTP request | Description
------------- | ------------- | -------------
[**list_price_lists**](PricingPriceListApi.md#list_price_lists) | **POST** /api/pricing/v1/price-list/list | Price list delta by revision


# **list_price_lists**
> PriceListDeltaResponse list_price_lists(price_list_delta_request, timeout=timeout)

Price list delta by revision

Returns the restaurant price list (sales prices) for a business day: a full export when knownRevision = -1, or a delta relative to a known revision. The method only reads prices — price list orders are written by a separate method. For incremental sync pass the revision of the previous response as knownRevision and its targetDate as knownDate

### Example

* Bearer Authentication (BearerAuth):

```python
import iikocloud_client
from iikocloud_client.models.price_list_delta_request import PriceListDeltaRequest
from iikocloud_client.models.price_list_delta_response import PriceListDeltaResponse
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
    api_instance = iikocloud_client.PricingPriceListApi(api_client)
    price_list_delta_request = iikocloud_client.PriceListDeltaRequest() # PriceListDeltaRequest | Request parameters
    timeout = 56 # int | Default: <code>15</code></br> Example: <code>10</code></br> Timeout in seconds.  (optional)

    try:
        # Price list delta by revision
        api_response = await api_instance.list_price_lists(price_list_delta_request, timeout=timeout)
        print("The response of PricingPriceListApi->list_price_lists:\n")
        pprint(api_response)
    except Exception as e:
        print("Exception when calling PricingPriceListApi->list_price_lists: %s\n" % e)
```



### Parameters


Name | Type | Description  | Notes
------------- | ------------- | ------------- | -------------
 **price_list_delta_request** | [**PriceListDeltaRequest**](PriceListDeltaRequest.md)| Request parameters | 
 **timeout** | **int**| Default: &lt;code&gt;15&lt;/code&gt;&lt;/br&gt; Example: &lt;code&gt;10&lt;/code&gt;&lt;/br&gt; Timeout in seconds.  | [optional] 

### Return type

[**PriceListDeltaResponse**](PriceListDeltaResponse.md)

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

