"""
Validate Relationships Between Datasets

1. Load the related Invoices dataset.
2. Inspect the columns and data types of both datasets.
3. Confirm InvoiceID data types are consistent across datasets.
4. Check for missing InvoiceID values in both datasets.
5. Confirm InvoiceID is unique within the Invoices dataset.
6. Identify approval records with unmatched InvoiceIDs.
7. Identify invoices without corresponding approval records.
8. Validate expected one-to-one or one-to-many relationships.
9. Validate ApproverID against the Employees dataset, if available.
10. Investigate and document relationship discrepancies.
11. Correct confirmed relationship errors where appropriate.
12. Perform final referential integrity validation.
"""