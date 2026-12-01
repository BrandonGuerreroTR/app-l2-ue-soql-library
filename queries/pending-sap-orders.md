---
id: pending-sap-orders
title: Orders stuck in SAP Pending status
question: How many orders are currently stuck in Pending status in SAP, for digital, non-digital or all channels?
description: Lists orders whose SAP status is Pending, created on or after a given date (today by default), with the related quote, its approval stage, the order status and the sold-to sub business unit. The channel filter selects orders from digital quotes only, non-digital quotes only, or all of them. Use it when many incidents about orders in Pending status start arriving, to validate the real number of stuck orders and report it.
org: glis2e
domain: cpq
tags: [pending-orders, stuck-orders, order, sap, sap-status, pending, incidents, digital-channel, order-monitoring]
objects: [Apttus_Config2__Order__c]
parameters:
  - name: channel
    type: choice
    description: Which orders to include, based on the related quote. digital = only digital-channel quotes, non-digital = only quotes outside the digital channel, all = every order regardless of channel
    options: [digital, non-digital, all]
    example: all
  - name: created_since
    type: datetime
    description: Only include orders created on or after this date. Accepts YYYY-MM-DD (read as midnight UTC) or a SOQL date literal such as TODAY or LAST_N_DAYS:7
    default: TODAY
    example: LAST_N_DAYS:7
columns: [Id, Apttus_QPConfig__ProposalId__r.Name, Name, Apttus_QPConfig__ProposalId__r.Apttus_Proposal__Approval_Stage__c, Apttus_Config2__Status__c, APTS_SAP_Status__c, CreatedDate, APTS_SSD_Sold_To__r.LCRM_Sub_BU__c]
cost: medium
status: draft
owner: brandon.guerrero
validated_on:
notes: This is the query the team runs when incidents about orders in Pending status start to pile up. The channel parameter has no default on purpose, so always confirm with the requester whether they want digital, non-digital or all orders before reporting a number. With channel=all the filter on the quote is removed, which also returns orders that have no related quote; with digital or non-digital those orders are left out. created_since defaults to TODAY, which matches the team's original CreatedDate = TODAY filter. Rows are sorted by LastModifiedDate descending.
---

```sql
SELECT Id, Apttus_QPConfig__ProposalId__r.Name, Name,
       Apttus_QPConfig__ProposalId__r.Apttus_Proposal__Approval_Stage__c,
       Apttus_Config2__Status__c, APTS_SAP_Status__c, CreatedDate,
       APTS_SSD_Sold_To__r.LCRM_Sub_BU__c
FROM Apttus_Config2__Order__c
WHERE APTS_SAP_Status__c = 'Pending'
AND CreatedDate >= {{created_since}}
AND Apttus_QPConfig__ProposalId__r.is_Digital_Channel__c = true --@ channel=digital
AND Apttus_QPConfig__ProposalId__r.is_Digital_Channel__c = false --@ channel=non-digital
ORDER BY LastModifiedDate DESC
```
