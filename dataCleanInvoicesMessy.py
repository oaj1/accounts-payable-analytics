import pandas as pd

#now lets read in the files
dfInvoiceMessy = pd.read_excel('Invoice_Dataset_Messy.xlsx')

"""
Data Cleaning Objectives

1. Profile the dataset and inspect data types. (/)
2. Identify and investigate missing values. (/)
3. Remove unnecessary whitespace. ()
4. Standardize capitalization. ()
5. Standardize categorical values. ()
6. Correct inconsistent data types. ()
7. Standardize currency formatting. ()
8. Standardize date formats. ()
9. Identify and resolve duplicate records. (/)
10. Validate primary key uniqueness. (/)
11. Validate foreign key relationships. ()
12. Identify logical date inconsistencies. ()
13. Investigate financial discrepancies. ()
14. Perform final data quality validation. ()
15. Export the cleaned dataset. ()
"""

#lets first profile the dataset

#first five records
dfInvoiceMessy.head()

#identify the number of rows and columns
dfInvoiceMessy.shape

#Inspect data tpes and non-null counts
dfInvoiceMessy.info()

#generate some descripitive stats
print(dfInvoiceMessy.describe(include='all'))

#count unique values by column
print(dfInvoiceMessy.nunique())

"""
Initial Data Profiling Findings:

- Dataset contains 31 records and 9 columns.
- InvoiceID contains a duplicate value.
- InvoiceNumber contains a duplicate value.
- VendorID 9999 requires referential integrity validation.
- Amount contains one missing value.
- Amount requires conversion to a numeric data type.
- All three date columns require datetime conversion.
- Status and ExpenseCategory require categorical validation.
"""

#lets now look into missing values

#lets first get a count of missing values
print(dfInvoiceMessy.isna().sum())

#lets get a better look at the amount column, since that is the only one with a missing value
print(dfInvoiceMessy[dfInvoiceMessy['Amount'].isna()])

#let fill in that missing value with average invoice amount
# Fill the missing amount for INV-1005-26017 with the average invoice amount.
missingInvoiceAmount = (
    dfInvoiceMessy['InvoiceNumber'].eq('INV-1005-26017')
    & dfInvoiceMessy['Amount'].isna()
)

if missingInvoiceAmount.any():
    invoiceAmounts = pd.to_numeric(
        dfInvoiceMessy['Amount'].replace(r'[$,]', '', regex=True)
    )
    dfInvoiceMessy.loc[missingInvoiceAmount, 'Amount'] = invoiceAmounts.mean()

invoice = dfInvoiceMessy.loc[
    dfInvoiceMessy['InvoiceNumber'] == 'INV-1005-26017'
]

print(invoice.to_string(index=False, float_format='{:.2f}'.format))


#Now lets Identify and investigate duplicate records
duplicateInvoices = dfInvoiceMessy.loc[
    dfInvoiceMessy.duplicated(subset=['InvoiceNumber'], keep=False)
]

print('Repeated invoice numbers')
print(duplicateInvoices.to_string(index=False))

#lets drop duplicate invoice numbers, keeping the first occurrence
dfInvoiceMessy = dfInvoiceMessy.drop_duplicates(subset=['InvoiceNumber'], keep='first')

#verify that duplicates have been removed
duplicateInvoices = dfInvoiceMessy.loc[
    dfInvoiceMessy.duplicated(subset=['InvoiceNumber'], keep=False)
]

print('Repeated invoice numbers after dropping duplicates')
print(duplicateInvoices.to_string(index=False))

"""
Data Cleaning Session Recap

Completed Objectives:
1. Profile the dataset and inspect data types.
2. Identify and investigate missing values.
9. Identify and resolve duplicate records.
10. Perform initial primary key uniqueness validation.

Key Findings and Resolutions:
- Original dataset contained 31 records and 9 columns.
- InvoiceID 17 (INV-1005-26017) contained a missing Amount.
- Missing amount was replaced with the mean invoice amount of
  $2,696.85 for fictional demonstration purposes.
- InvoiceID 10 (INV-1010-26010) appeared twice, with inconsistent
  date representations.
- Removed the duplicate invoice record, retaining the first occurrence.
- Verified that no duplicate invoice numbers remain.
- Dataset now contains 30 records.

Outstanding Issues:
- VendorID 9999 requires referential integrity validation.
- Amount requires permanent conversion to a numeric data type.
- InvoiceDate, ReceivedDate, and DueDate require datetime conversion.
- Status and ExpenseCategory require standardization.
- Primary key uniqueness should be revalidated after cleaning.
- Duplicate detection should be repeated after text standardization.
- Mean imputation was performed before duplicate removal.

Next Session:
- Objective 3: Remove unnecessary whitespace.
- Objective 4: Standardize capitalization.
- Objective 5: Standardize categorical values.
"""