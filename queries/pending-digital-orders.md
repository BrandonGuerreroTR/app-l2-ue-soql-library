---
id: pending-digital-orders
title: Pending digital orders not yet completed in SAP
question: Which digital quotes were accepted and ordered by the customer but are still not completed in SAP?
description: Lists Quote/Proposal records from the digital channel that reached the Accepted approval stage, where the customer clicked the digital order form, and whose SAP order status is anything other than Order Completed, created on or after a given date. Most recent activity first. Use it to find pending, delayed or stuck digital orders.
org: glis2e
domain: cpq
tags: [pending-orders, digital, quote, proposal, sap, order-status, stuck-orders, digital-commerce]
objects: [Apttus_Proposal__Proposal__c]
parameters:
  - name: created_since
    type: date
    description: Only include quotes created on or after this date. Accepts YYYY-MM-DD or a SOQL date literal such as LAST_N_DAYS:90
    default: LAST_N_DAYS:90
    example: 2026-01-01
columns: [Id, Name, Apttus_Proposal__Approval_Stage__c, APTS_SAP_Order_Status__c, APTS_Approval_Segment__c, Digital_Quote_Type__c, CreatedDate, Digital_Order_Placed_Time__c]
cost: medium
status: draft
owner: brandon.guerrero
validated_on:
notes: The created_since filter defaults to the last 90 days; widen it (for example LAST_N_DAYS:365) to find older stuck orders. In SOQL the <> operator also returns records where APTS_SAP_Order_Status__c is blank, so quotes with no SAP status yet are included. Rows are sorted by LastActivityDate descending, a date field that is not selected. Quote/Proposal (Apttus_Proposal__Proposal__c) is the CPQ quoting object in use in this org; the standard Quote object is not. The base query was provided by the team, and field names have not yet been confirmed with describe.
---

```sql
SELECT Id, Name, Apttus_Proposal__Approval_Stage__c, APTS_SAP_Order_Status__c,
       APTS_Approval_Segment__c, Digital_Quote_Type__c, CreatedDate,
       Digital_Order_Placed_Time__c
FROM Apttus_Proposal__Proposal__c
WHERE Apttus_Proposal__Approval_Stage__c = 'Accepted'
AND is_Digital_Channel__c = true
AND APTS_SAP_Order_Status__c <> 'Order Completed'
AND Digital_Order_Form_Clicked__c = true
AND CreatedDate >= {{created_since}}
ORDER BY LastActivityDate DESC
```
