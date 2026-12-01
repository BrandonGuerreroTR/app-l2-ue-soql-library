---
id: db-categories-by-proposal
title: Products and DB categories included in a proposal
question: Which products and DB categories are included in a given quote/proposal?
description: Returns the Digital Product Plans records (DB group, DB category, SLF jurisdiction and help texts) for every product on the active, non-cancelled lines of one Quote/Proposal, ordered by DB group and DB category sort order. Use it to see what content categories a proposal gives the customer.
org: glis2e
domain: cpq
tags: [db-category, db-group, proposal, quote, product-plan, digital-product-plans, line-item, slf, catalog]
objects: [Digital_Product_Plans__c, Apttus_Proposal__Proposal_Line_Item__c]
parameters:
  - name: proposal_id
    type: id
    description: Id of the Quote/Proposal (Apttus_Proposal__Proposal__c)
    example: a4NPA000002lvw92AA
columns: [Id, Material_Number__c, Material_Description__c, Product__c, Subscription_Number__c, Business_Unit__c, DB_Group__c, DB_Group_Sort_Order__c, DB_Category__c, DB_Category_Sort_Order__c, SLF_Jurisdiction__c, SLF_Help_Text__c, Additional_Help_Text__c]
cost: low
status: draft
owner: brandon.guerrero
validated_on:
notes: Uses a semi-join, so plans are matched through Product__c on Digital_Product_Plans__c and Apttus_Proposal__Product__c on the proposal line items. Plans whose Product__c is empty never match, even when the material number is the same (Product__c was empty for the plans of material 43383588), so a proposal can return fewer rows than db-categories-by-material-number gives for its materials. Lines with LineStatus Cancelled are excluded; the <> operator keeps lines with a blank status. A product that appears on several lines returns its plans only once. The base query was provided by the team with the proposal Id hardcoded; it is now a parameter.
---

```sql
SELECT Id, Material_Number__c, Material_Description__c, Product__c,
       Subscription_Number__c, Business_Unit__c, DB_Group__c,
       DB_Group_Sort_Order__c, DB_Category__c, DB_Category_Sort_Order__c,
       SLF_Jurisdiction__c, SLF_Help_Text__c, Additional_Help_Text__c
FROM Digital_Product_Plans__c
WHERE Product__c IN (
    SELECT Apttus_Proposal__Product__c
    FROM Apttus_Proposal__Proposal_Line_Item__c
    WHERE Apttus_Proposal__Proposal__c = '{{proposal_id}}'
    AND Apttus_QPConfig__LineStatus__c <> 'Cancelled'
)
ORDER BY DB_Group_Sort_Order__c, DB_Category_Sort_Order__c
```
