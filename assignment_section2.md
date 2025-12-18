1.1.1 [5 marks]
Figure out how to sample and combine the files.
________________________________________
Note: It is not mandatory to use the method specified above. While sampling, you only need to make sure that your sampled data represents the overall data of all the months accurately.
Code 
from google.colab import drive
drive.mount('/content/drive')
# Take a small percentage of entries from each hour of every date.
# Iterating through the monthly data:
#   read a month file -> day -> hour: append sampled data -> move to next hour -> move to next day after 24 hours -> move to next month file
# Create a single dataframe for the year combining all the monthly data

# Select the folder having data files
import os

# Select the folder having data files
data_folder = '/content/drive/MyDrive/NYU_TAXI_Assignment/Datasets/trip_records/'

# Create a list of all the twelve files to read
file_list = os.listdir(data_folder)
print("Total files:", len(file_list))
print("Files:", file_list)

# initialise an empty dataframe to store all the sampaled data
df = pd.DataFrame()

# sampling fraction 
# The assignment mentions 5%, but that is still too high
# We need around 2.5-3 lakh rows as per assignment requirement
# So we use 0.008 (0.8%) to get approx 3 lakh rows
# This was clarified by Umang in Daily Doubt session
sample_frac = 0.008

# go through each file one by one
for file_name in file_list:
    try:
        print(f"Processing: {file_name}")
        
        # read the parquet file
        file_path = data_folder + file_name
        month_data = pd.read_parquet(file_path)
        
        # extract date and hour from pickup datetime
        month_data['pickup_date'] = month_data['tpep_pickup_datetime'].dt.date
        month_data['pickup_hour'] = month_data['tpep_pickup_datetime'].dt.hour
        
        # dataframe to store sampled data for this month
        sampled_data = pd.DataFrame()
        
        # get all unique dates in this month
        dates = month_data['pickup_date'].unique()
        
        # loop through each date
        for date in dates:
            # get data for this date
            date_data = month_data[month_data['pickup_date'] == date]
            
            # loop through each hour (0 to 23)
            for hour in range(24):
                # get data for this hour
                hour_data = date_data[date_data['pickup_hour'] == hour]
                
                # if there is data for this hour, sample it
                if len(hour_data) > 0:
                    sample = hour_data.sample(frac=sample_frac, random_state=42)
                    sampled_data = pd.concat([sampled_data, sample])
        
        # add this months data to main dataframe
        df = pd.concat([df, sampled_data])
        print(f"  Sampled {len(sampled_data)} rows from {file_name}")
        
        # delete variables to free memory
        del month_data
        del sampled_data
        
    except Exception as e:
        print(f"Error reading {file_name}: {e}")

print("FINAL RESULT:")
print(f"Total sampled rows: {len(df)}")
print(f"Shape: {df.shape}")
print(f"\nThis is approximately {len(df)/100000:.1f} lakh rows")

Total files: 12
Files: ['2023-9.parquet', '2023-5.parquet', '2023-6.parquet', '2023-2.parquet', '2023-1.parquet', '2023-8.parquet', '2023-7.parquet', '2023-10.parquet', '2023-3.parquet', '2023-12.parquet', '2023-4.parquet', '2023-11.parquet']
Processing: 2023-9.parquet
  Sampled 22547 rows from 2023-9.parquet
Processing: 2023-5.parquet
  Sampled 23113 rows from 2023-5.parquet
Processing: 2023-6.parquet
  Sampled 26068 rows from 2023-6.parquet
Processing: 2023-2.parquet
  Sampled 26980 rows from 2023-2.parquet
Processing: 2023-1.parquet
  Sampled 24338 rows from 2023-1.parquet
Processing: 2023-8.parquet
  Sampled 23006 rows from 2023-8.parquet
Processing: 2023-7.parquet
  Sampled 27838 rows from 2023-7.parquet
Processing: 2023-10.parquet
  Sampled 27876 rows from 2023-10.parquet
Processing: 2023-3.parquet
  Sampled 26201 rows from 2023-3.parquet
Processing: 2023-12.parquet
  Sampled 26673 rows from 2023-12.parquet
Processing: 2023-4.parquet
  Sampled 22334 rows from 2023-4.parquet
Processing: 2023-11.parquet
  Sampled 26423 rows from 2023-11.parquet
FINAL RESULT:
Total sampled rows: 303397
Shape: (303397, 22)

This is approximately 3.0 lakh rows
 Store the df in csv/parquet
# df.to_parquet('')

# Save the sampled data to Drive so I don't have to run sampling again

save_path = '/content/drive/MyDrive/NYU_TAXI_Assignment/Datasets/sampled_taxi_data_2023.csv'
df.to_csv(save_path, index=False)  
print(f"Data saved to: {save_path}")
print(f"Total rows: {len(df)}")
After combining the data files into one DataFrame, convert the new DataFrame to a CSV or parquet file and store it to use directly.
Ideally, you can try keeping the total entries to around 250,000 to 300,000.


We are here 
2 Data Cleaning
Now we can load the new data directly.
# Load the new data file

df = pd.read_csv('/content/drive/MyDrive/NYU_TAXI_Assignment/Datasets/sampled_taxi_data_2023.csv')
# df.head()

df.head()
# df.info()

df.info()
<class 'pandas.core.frame.DataFrame'>
RangeIndex: 303397 entries, 0 to 303396
Data columns (total 22 columns):
 #   Column                 Non-Null Count   Dtype  
---  ------                 --------------   -----  
 0   VendorID               303397 non-null  int64  
 1   tpep_pickup_datetime   303397 non-null  object 
 2   tpep_dropoff_datetime  303397 non-null  object 
 3   passenger_count        293215 non-null  float64
 4   trip_distance          303397 non-null  float64
 5   RatecodeID             293215 non-null  float64
 6   store_and_fwd_flag     293215 non-null  object 
 7   PULocationID           303397 non-null  int64  
 8   DOLocationID           303397 non-null  int64  
 9   payment_type           303397 non-null  int64  
 10  fare_amount            303397 non-null  float64
 11  extra                  303397 non-null  float64
 12  mta_tax                303397 non-null  float64
 13  tip_amount             303397 non-null  float64
 14  tolls_amount           303397 non-null  float64
 15  improvement_surcharge  303397 non-null  float64
 16  total_amount           303397 non-null  float64
 17  congestion_surcharge   293215 non-null  float64
 18  Airport_fee            269450 non-null  float64
 19  pickup_date            303397 non-null  object 
 20  pickup_hour            303397 non-null  int64  
 21  airport_fee            23765 non-null   float64
dtypes: float64(13), int64(5), object(4)
memory usage: 50.9+ MB


2.1 Fixing Columns
[10 marks]
Fix/drop any columns as you seem necessary in the below sections
________________________________________
2.1.1 [2 marks]
Fix the index and drop unnecessary columns
# Fix the index and drop any columns that are not needed
2.1.2 [3 marks]
There are two airport fee columns. This is possibly an error in naming columns. Let's see whether these can be combined into a single column.
# Combine the two airport fee columns
2.1.3 [5 marks]
Fix columns with negative (monetary) values
# check where values of fare amount are negative
Did you notice something different in the RatecodeID column for above records?
# Analyse RatecodeID for the negative fare amounts
# Find which columns have negative values
# fix these negative values
2.2 Handling Missing Values
Find the proportion of missing values in each column
# Find the proportion of missing values in each column

Handling missing values in passenger_count
# Display the rows with null values
# Impute NaN values in 'passenger_count'

Did you find zeroes in passenger_count? Handle these.
Handle missing values in RatecodeID
# Fix missing values in 'RatecodeID'
Impute NaN in congestion_surcharge
# handle null values in congestion_surcharge
Are there missing values in other columns? Did you find NaN values in some other set of columns? Handle those missing values below.
# Handle any remaining missing values
2.3 Handling Outliers
Before we start fixing outliers, let's perform outlier analysis.
# Describe the data and check if there are any potential outliers present
# Check for potential out of place values in various columns
Based on the above analysis, it seems that some of the outliers are present due to errors in registering the trips. Fix the outliers.
Some points you can look for:
•	Entries where trip_distance is nearly 0 and fare_amount is more than 300
•	Entries where trip_distance and fare_amount are 0 but the pickup and dropoff zones are different (both distance and fare should not be zero for different zones)
•	Entries where trip_distance is more than 250 miles.
•	Entries where payment_type is 0 (there is no payment_type 0 defined in the data dictionary)
These are just some suggestions. You can handle outliers in any way you wish, using the insights from above outlier analysis.
________________________________________
How will you fix each of these values? Which ones will you drop and which ones will you replace?
________________________________________
First, let us remove 7+ passenger counts as there are very less instances.
# remove passenger_count > 6
# Continue with outlier handling
# Do any columns need standardising?

