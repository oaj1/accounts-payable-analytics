import pandas as pd

#now lets read in the files
dfInvoiceMessy = pd.read_excel('Invoice_Dataset_Messy.xlsx')

"""
Data Cleaning Objectives

1. Profile the dataset and inspect data types. (/)
2. Identify and investigate missing values. (/)
3. Remove unnecessary whitespace. (/)
4. Standardize capitalization. (/)
5. Standardize categorical values. (/)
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



#now lets go through each column and row and make sure to remove any unnecessary whitespace
def count_padded(df):
    return df.map(lambda x: isinstance(x, str) and x != x.strip()).sum()

# Remove leading and trailing whitespace from all text values
print('Padded values before:')
print(count_padded(dfInvoiceMessy))

dfInvoiceMessy = dfInvoiceMessy.applymap(lambda x: x.strip() if isinstance(x, str) else x)

print('Padded values after:')
print(count_padded(dfInvoiceMessy))

#now lets standardize capitalization for all text columns
def count_not_upper(df):
    return df.map(lambda x: isinstance(x, str) and x != x.upper()).sum()

# Standardize capitalization for all text columns
print('Values not in uppercase before:')
print(count_not_upper(dfInvoiceMessy))

dfInvoiceMessy = dfInvoiceMessy.applymap(lambda x: x.upper() if isinstance(x, str) else x)

print('Values not in uppercase after:')
print(count_not_upper(dfInvoiceMessy))

"""
Data Cleaning Session Recap

Completed Objectives:
1. Profile the dataset and inspect data types.
2. Identify and investigate missing values.
3. Remove unnecessary whitespace.
4. Standardize capitalization.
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
- Removed leading and trailing whitespace from one Status value and
  one ExpenseCategory value.
- Converted all text values to uppercase (30 values changed in each of
  Status and ExpenseCategory).
- Status now has 3 distinct values and ExpenseCategory has 11.

Outstanding Issues:
- VendorID 9999 requires referential integrity validation.
- Amount requires permanent conversion to a numeric data type.
- InvoiceDate, ReceivedDate, and DueDate require datetime conversion.
  At least one raw row stores dates as Excel serial numbers (e.g. 46294).
- Status and ExpenseCategory values still need to be confirmed as part
  of categorical standardization.
- Primary key uniqueness should be revalidated after cleaning.
- Duplicate detection should be repeated after text standardization.
- Mean imputation was performed before duplicate removal.
- Replace deprecated DataFrame.applymap calls with DataFrame.map.


"""

#now to standardize categorical variables
# Standardize categorical variables
dfInvoiceMessy['Status'] = (
    dfInvoiceMessy['Status'].str.strip().str.upper()
)

dfInvoiceMessy['ExpenseCategory'] = (
    dfInvoiceMessy['ExpenseCategory'].str.strip().str.upper()
)

#lets check that the categorical variables have been standardized
print('Distinct Status values:')
print(dfInvoiceMessy['Status'].unique())
print('Distinct ExpenseCategory values:')
print(dfInvoiceMessy['ExpenseCategory'].unique())


#Now its time to correct any inconsistent datatypes
# Remove currency formatting and convert to numeric
dfInvoiceMessy['Amount'] = pd.to_numeric(
    dfInvoiceMessy['Amount'].astype(str)
    .str.replace('$', '', regex=False)
    .str.replace(',', '', regex=False),
    errors='coerce'
)

# Standardize date columns
dfInvoiceMessy['InvoiceDate'] = pd.to_datetime(
    dfInvoiceMessy['InvoiceDate'], format='mixed', errors='coerce'
)

dfInvoiceMessy['ReceivedDate'] = pd.to_datetime(
    dfInvoiceMessy['ReceivedDate'], format='mixed', errors='coerce'
)

dfInvoiceMessy['DueDate'] = pd.to_datetime(
    dfInvoiceMessy['DueDate'], format='mixed', errors='coerce'
)

# Verify data types
print(dfInvoiceMessy.dtypes)
print(dfInvoiceMessy.isna().sum())