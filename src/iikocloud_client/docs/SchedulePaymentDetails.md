# SchedulePaymentDetails


## Properties

Name | Type | Description | Notes
------------ | ------------- | ------------- | -------------
**other_payments_sum** | **float** | Automatic penalties (≤ 0) | [optional] 
**overtime_paid_minutes** | **int** | Overtime paid minutes | [optional] 
**overtime_payment_sum** | **float** | Overtime payment sum | [optional] 
**regular_paid_minutes** | **int** | Regular paid minutes | [optional] 
**regular_payment_sum** | **float** | Regular payment sum | [optional] 
**salary_organization_id** | **UUID** | UUID of the salary organization; RMS does not return it — null | [optional] 
**salary_organization_name** | **str** | Name of the salary organization; RMS does not return it — null | [optional] 

## Example

```python
from iikocloud_client.models.schedule_payment_details import SchedulePaymentDetails

# TODO update the JSON string below
json = "{}"
# create an instance of SchedulePaymentDetails from a JSON string
schedule_payment_details_instance = SchedulePaymentDetails.from_json(json)
# print the JSON string representation of the object
print(SchedulePaymentDetails.to_json())

# convert the object into a dict
schedule_payment_details_dict = schedule_payment_details_instance.to_dict()
# create an instance of SchedulePaymentDetails from a dict
schedule_payment_details_from_dict = SchedulePaymentDetails.from_dict(schedule_payment_details_dict)
```
[[Back to Model list]](../README.md#documentation-for-models) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to README]](../README.md)


