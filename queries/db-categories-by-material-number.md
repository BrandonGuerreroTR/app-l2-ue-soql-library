---
id: db-categories-by-material-number
title: DB categories associated with a material number
question: Which DB categories and DB groups are associated with a given material number?
description: Returns the Digital Product Plans records for one material number, with the product, subscription number, business unit, DB group and category (and their sort orders), SLF jurisdiction and help texts. Use it to see how a material is categorized for digital products.
org: glis2e
domain: cpq
tags: [db-category, db-group, material-number, product-plan, digital-product-plans, slf, jurisdiction, catalog]
objects: [Digital_Product_Plans__c]
parameters:
  - name: material_number
    type: string
    description: Material number to look up (kept as text, so leading zeros are preserved)
    example: 43383588
columns: [Id, Material_Number__c, Material_Description__c, Product__c, Subscription_Number__c, Business_Unit__c, DB_Group__c, DB_Group_Sort_Order__c, DB_Category__c, DB_Category_Sort_Order__c, SLF_Jurisdiction__c, SLF_Help_Text__c, Additional_Help_Text__c]
cost: low
status: draft
owner: brandon.guerrero
validated_on:
notes: A single material number can return several rows, one per DB group and category combination. The base query was provided by the team with the material number hardcoded; it is now a parameter. Field names were confirmed with describe on 2026-12-01; for material 43383588 it returned 68 rows (Product__c was empty).
---

```sql
SELECT Id, Material_Number__c, Material_Description__c, Product__c,
       Subscription_Number__c, Business_Unit__c, DB_Group__c,
       DB_Group_Sort_Order__c, DB_Category__c, DB_Category_Sort_Order__c,
       SLF_Jurisdiction__c, SLF_Help_Text__c, Additional_Help_Text__c
FROM Digital_Product_Plans__c
WHERE Material_Number__c = '{{material_number}}'
```
