import pandas as pd

#now lets read in the files
dfApprovalMessy = pd.read_excel('Approvals_Dataset_Messy.xlsx')

"""
Data Cleaning Objectives

1. Identify missing values. (/)
2. Remove duplicate records. (/)
3. Remove unnecessary whitespace (/).
4. Standardize capitalization (/).
5. Standardize categorical values (/).
6. Correct inconsistent data types(/).
7. Standardize currency formatting (/).
8. Standardize date formats (/).
10. Identify logical date inconsistencies(/).
11. Investigate financial discrepancies (/).
"""


#Okay, first step, lets identify missing values
print(dfApprovalMessy.isnull().sum())

#RejectionReason column has 30 empty values
#There are 31 rows, most are approved, however, two rows are rejected
#one row states for a potential duplicate, the other has no rejection reason (likely should have one)

#Decision date and approverID show null count of one
#lets take a look at approverID and decision date with null values
print(dfApprovalMessy[dfApprovalMessy['ApproverID'].isnull() | dfApprovalMessy['DecisionDate'].isnull()])


#From result we see approvalID is ID 27.
#however, it is pending, so decision date should be null
#for missing approverID, after flagging, we discovered its ID
#I will now fill in the missing approverID with the discovered ID
dfApprovalMessy.loc[dfApprovalMessy['ApprovalID'] == 27,'ApproverID'] = 'EMP-2103'
dfApprovalMessy.loc[dfApprovalMessy['ApprovalID'] == 27,'DecisionDate'] = '2026-11-12'

#Verify that the missing approverID has been filled
#lets print approverID for the row with ApprovalID 27 and decision date
print(dfApprovalMessy.loc[
    dfApprovalMessy['ApprovalID'] == 27, ['ApprovalID', 'ApproverID', 'DecisionDate']
])


#Okay, now that we have filled in the missing approverID, lets now consult with manager about missing rejection reason for 
#the row that is pending but now we added approvalID, we can make it Approved
dfApprovalMessy.loc[dfApprovalMessy['ApprovalID'] == 27, ['ApprovalStatus']] = 'Approved'

#Verify that the status has been updated
print(dfApprovalMessy.loc[
    dfApprovalMessy['ApprovalID'] == 27, ['ApprovalID', 'ApprovalStatus']
])


#Now that we fixed that, and after having manually reviewed record ApprovalID 20 as well,
#ApprovalID 20 is NOT a duplicate, having double checked the file, we will make it approved.
dfApprovalMessy.loc[
    dfApprovalMessy['ApprovalID'] == 20,
    'ApprovalStatus'
] = 'Approved'

# Remove the obsolete rejection reason
dfApprovalMessy.loc[
    dfApprovalMessy['ApprovalID'] == 20,
    'RejectionReason'
] = ''

# Replace remaining missing rejection reasons
dfApprovalMessy['RejectionReason'] = (
    dfApprovalMessy['RejectionReason'].fillna('')
)

# Verify the changes.

print(dfApprovalMessy.loc[
    dfApprovalMessy['ApprovalID'] == 20,
    ['ApprovalID', 'ApprovalStatus', 'RejectionReason']
])

#check for nulls one last time
print(dfApprovalMessy.isnull().sum())

#Now lets look for duplicate records
duplicates = dfApprovalMessy[
    dfApprovalMessy.duplicated(
        subset=['ApprovalID'],
        keep=False
    )
]
print(duplicates)
print("No duplicate ApprovalIDs:", duplicates.empty)

#lets clear whitespace from string columns
text_cols = dfApprovalMessy.select_dtypes(include="object").columns
dfApprovalMessy[text_cols] = dfApprovalMessy[text_cols].apply(
    lambda col: col.map(
        lambda value: value.strip() if isinstance(value, str) else value
    )
)

has_whitespace = dfApprovalMessy[text_cols].apply(
    lambda col: col.map(
        lambda value: isinstance(value, str) and value != value.strip()
    ).any()
)

print(has_whitespace)  # False for every column means it's clear
print("All clear:", not has_whitespace.any())

#Now it is time to capitalize string columns
dfApprovalMessy[text_cols] = dfApprovalMessy[text_cols].apply(
    lambda col: col.map(
        lambda value: value.upper() if isinstance(value, str) else value
    )
)

#Verify that the capitalization has been applied
not_uppercase = dfApprovalMessy[text_cols].apply(
    lambda col: col.map(
        lambda value: isinstance(value, str) and value != value.upper()
    ).any()
)
print(not_uppercase)
print("All string values are uppercase:", not not_uppercase.any())


# Investigate original date values for duplicated IDs
print(duplicates[
    ['ApprovalID', 'SubmittedDate', 'DecisionDate']
])

# Convert date columns to datetime format
dfApprovalMessy['SubmittedDate'] = pd.to_datetime(
    dfApprovalMessy['SubmittedDate']
)

dfApprovalMessy['DecisionDate'] = pd.to_datetime(
    dfApprovalMessy['DecisionDate']
)

# Verify the changes
print(dfApprovalMessy[['ApprovalID', 'SubmittedDate', 'DecisionDate']])


# PART E - Identify logical date inconsistencies
invalid_dates = dfApprovalMessy[
    dfApprovalMessy['DecisionDate'] <
    dfApprovalMessy['SubmittedDate']
]

print("Records with logical date inconsistencies:")
print(invalid_dates)


# Remove the confirmed duplicate ApprovalID 16
bad_duplicate = (
    dfApprovalMessy['ApprovalID'].eq(16)
    & dfApprovalMessy['SubmittedDate'].eq(
        pd.Timestamp('1970-01-01 00:00:00.000046312')
    )
    & dfApprovalMessy['DecisionDate'].eq(
        pd.Timestamp('1970-01-01 00:00:00.000046318')
    )
)

dfApprovalMessy = dfApprovalMessy.drop(
    index=dfApprovalMessy.index[bad_duplicate]
)


# Identify incorrect dates for ApprovalID 18
incorrect_date = (
    (dfApprovalMessy['ApprovalID'] == 18)
    &
    (dfApprovalMessy['DecisionDate'] <
     dfApprovalMessy['SubmittedDate'])
)

dfApprovalMessy.loc[
    incorrect_date,
    ['SubmittedDate', 'DecisionDate']
] = dfApprovalMessy.loc[
    incorrect_date,
    ['DecisionDate', 'SubmittedDate']
].values

# Verify the changes for ApprovalID 16
print(dfApprovalMessy.loc[
    dfApprovalMessy['ApprovalID'] == 16,
    ['ApprovalID', 'SubmittedDate', 'DecisionDate']
])


# Verify the changes for ApprovalID 18
print(dfApprovalMessy.loc[
    dfApprovalMessy['ApprovalID'] == 18,
    ['ApprovalID', 'SubmittedDate', 'DecisionDate']
])


# PART E - Final logical date validation
invalid_dates = dfApprovalMessy[
    dfApprovalMessy['DecisionDate'] <
    dfApprovalMessy['SubmittedDate']
]

print("Remaining logical date inconsistencies:")
print(invalid_dates)

print("No reversed dates remaining:", invalid_dates.empty)


# Display final results
print(dfApprovalMessy[['ApprovalID', 'SubmittedDate', 'DecisionDate']])

# Final duplicate validation
duplicates = dfApprovalMessy[
    dfApprovalMessy.duplicated(
        subset=['ApprovalID'],
        keep=False
    )
]

print("Remaining duplicate ApprovalIDs:")
print(duplicates)

print("No duplicate ApprovalIDs:", duplicates.empty)


#Now its time to standardize categorical variables
#categorical variables include,ApprovalStatus & ApproverDepartment

#lets first look at ApprovalStatus distinct values
print(dfApprovalMessy['ApprovalStatus'].unique())

#Also lets look at ApprovalStatus padding
print(dfApprovalMessy['ApprovalStatus'].str.strip().unique())


print(dfApprovalMessy['ApproverDepartment'].unique())

#Also lets look at ApprovedDepartment padding
print(dfApprovalMessy['ApproverDepartment'].str.strip().unique())

#Count Categorical Values 
print(dfApprovalMessy['ApprovalStatus'].value_counts())

print(dfApprovalMessy['ApproverDepartment'].value_counts())

#Validate ApprovalStatus against valid values
valid_statuses = ['APPROVED', 'REJECTED', 'PENDING']

invalid_statuses = dfApprovalMessy[
    ~dfApprovalMessy['ApprovalStatus'].isin(valid_statuses)
]

print(invalid_statuses)
print("All approval statuses valid:", invalid_statuses.empty)


#Now its time to standardize currency formatting
#The field for that is ApprovalLimit
#Remove padding from ApprovalLimit
dfApprovalMessy['ApprovalLimit'] = (
    dfApprovalMessy['ApprovalLimit'].astype('string').str.strip()
)
#Now after removing padding, let's standardize the currency formatting
dfApprovalMessy['ApprovalLimit'] = (
    dfApprovalMessy['ApprovalLimit']
    .replace({r'\$': '', ',': ''}, regex=True)
    .astype(float)
)

#lets make sure each ApprovalLimit is now a float with two decimal places
dfApprovalMessy['ApprovalLimit'] = dfApprovalMessy['ApprovalLimit'].round(2)

# Validate the results
print(dfApprovalMessy['ApprovalLimit'].dtype)
print(dfApprovalMessy['ApprovalLimit'].isna().sum())
print(dfApprovalMessy['ApprovalLimit'].head(10))


#now I'm going to standardize the ApprovalLimit field to decimal format 
#with two decimal places. as its currency
formattedApprovalLimit = dfApprovalMessy['ApprovalLimit'].map(
    lambda x: f"{x:.2f}"
)
print(formattedApprovalLimit)

#check data types in excel file 
print(dfApprovalMessy.dtypes)

# STEP 6 - Standardize inconsistent data types

# Identify columns that should contain strings
string_cols = [
    'ApproverID',
    'ApproverDepartment',
    'ApprovalStatus',
    'RejectionReason'
]

# Convert columns to string data type
dfApprovalMessy[string_cols] = (
    dfApprovalMessy[string_cols].astype('string')
)

# Verify data types
print(dfApprovalMessy.dtypes)

# Verify conversions have not introduced missing values
print(dfApprovalMessy.isnull().sum())

print(dfApprovalMessy.loc[
    dfApprovalMessy['ApprovalStatus'] == 'REJECTED',
    ['ApprovalID', 'ApprovalStatus', 'RejectionReason']
])


#approvalID rejection status is missing, however, the reason is for missing supporting documentation, I'll manually add
dfApprovalMessy.loc[
    dfApprovalMessy['ApprovalID'] == 22,
    'RejectionReason'
] = 'MISSING SUPPORTING DOCUMENTATION'

print(dfApprovalMessy.loc[
    dfApprovalMessy['ApprovalID'] == 22,
    ['ApprovalID','ApprovalStatus','RejectionReason']
])

# Export the cleaned Approvals dataset
dfApprovalMessy.to_excel(
    'Approvals_Dataset_Cleaned.xlsx',
    index=False
)

print("Cleaned Approvals dataset successfully exported.")