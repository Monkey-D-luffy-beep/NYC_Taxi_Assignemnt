# Report: Optimising NYC Taxi Operations

Include your visualisations, analysis, results, insights, and outcomes. Explain your methodology and approach to the tasks. Add your conclusions to the sections.

---

## 1. Data Preparation

### 1.1 Loading the dataset

#### 1.1.1 Sample the data and combine the files

So the first thing I did was check how much data we are dealing with. When I loaded just January 2023 file, it had around 3 million rows. If I multiply that by 12 months, we are looking at roughly 36 million entries which is way too much to handle on a normal laptop.

The assignment mentioned using 5% sampling but even that was giving around 1.8 million rows. So after discussing in the daily doubt session with Umang, I used a 0.8% sampling fraction (frac=0.008) which gave me around 293,000 rows. This is within the recommended 250K-300K range.

My approach was to sample by date AND hour, not just hour. This is because if I only sample by hour, I might miss daily patterns. For example Monday 6pm could be different from Friday 6pm. By sampling each date's each hour separately, I preserve both hourly and daily patterns in the data.

I went through all 12 parquet files one by one, extracted date and hour from pickup datetime, and then sampled 0.8% from each hour of each date. Finally combined everything into one dataframe and saved as CSV.

[IMAGE: Output showing "Total sampled rows: 293xxx" and file list]

---

## 2. Data Cleaning

### 2.1 Fixing Columns

#### 2.1.1 Fix the index

I skipped this step initially and came back to it later after understanding the data better. The default index from pandas was fine for my analysis.

#### 2.1.2 Combine the two airport_fee columns

This was interesting. When I checked the data, I found two columns - "Airport_fee" and "airport_fee" (different capitalization). Initially I thought maybe these are different things but when I checked them:

- Airport_fee had around 19,466 non-null entries
- airport_fee had around 277,085 non-null entries
- There was ZERO intersection between them (no row had both values)

So basically what happened is the column got split into two somehow during the original data processing. Since there is no overlap, I simply combined them using fillna - if Airport_fee is empty, use airport_fee value. I created a new column called "airport_fee_combined" which has all the values properly.

[IMAGE: Output showing Non_null, Null entries for both columns]

### 2.2 Handling Missing Values

#### 2.2.1 Find the proportion of missing values in each column

When I checked for missing values, I found something interesting:
- passenger_count: 10,182 missing (3.36%)
- RatecodeID: 10,182 missing (3.36%)
- store_and_fwd_flag: 10,182 missing (3.36%)
- congestion_surcharge: 10,182 missing (3.36%)
- airport_fee_combined: 10,182 missing (3.36%)

All of them have exactly the same number! So I checked if these are the same rows and yes, all 5 columns are null in the exact same 10,182 rows. This means something went wrong during data collection for these specific trips.

[IMAGE: Missing values output]

#### 2.2.2 Handling missing values in passenger_count

Since all the missing values are in the same rows across multiple columns, I decided to drop these rows entirely. Imputing passenger count with mode or median would not be accurate since we dont know if it was 1 person or 4 people. Better to remove these ambiguous entries.

After removing: Data went from ~303K rows to ~293K rows.

#### 2.2.3 Handle missing values in RatecodeID

After removing the rows with missing passenger_count, RatecodeID also had zero missing values now since they were in the same rows. So no additional handling needed.

#### 2.2.4 Impute NaN in congestion_surcharge

Same as above - all missing values were removed when we handled passenger_count. Zero missing values remaining.

### 2.3 Handling Outliers and Standardising Values

#### 2.3.1 Check outliers in payment type, trip distance and tip amount columns

First I made boxplots to visualize the outliers in trip_distance, fare_amount, trip_duration and tip_amount. The plots showed a LOT of outliers - there were some trips showing 100+ miles distance and fares of 500+ dollars.

Then I identified and removed these outliers:
- trip_distance ~0 but fare > 300: 6 rows (error in recording)
- trip_distance > 70 miles: 5 rows (too far for NYC taxi)
- payment_type = 0: 0 rows (invalid but none found)
- trip_duration > 2000 minutes: 1 row (more than 33 hours - not possible)
- fare_amount > 400: 7 rows (extremely high fares)

Total outliers removed: Around 19 rows. After cleaning, I had approximately 293,000 clean rows to work with.

[IMAGE: Boxplots showing outliers before cleaning]

---

## 3. Exploratory Data Analysis

### 3.1 General EDA: Finding Patterns and Trends

#### 3.1.1 Classify variables into categorical and numerical

I categorized the variables as follows:

Categorical Variables:
- VendorID (1 or 2)
- RatecodeID (1-6)
- PULocationID and DOLocationID (zone IDs)
- payment_type (1-4)
- store_and_fwd_flag (Y/N)

Numerical Variables:
- passenger_count
- trip_distance
- fare_amount, extra, mta_tax, tip_amount, tolls_amount
- improvement_surcharge, total_amount, congestion_surcharge
- trip_duration

Temporal Variables:
- tpep_pickup_datetime
- tpep_dropoff_datetime
- pickup_hour, day_of_week, month

#### 3.1.2 Analyse the distribution of taxi pickups by hours, days of the week, and months

Hourly Distribution:
Looking at the bar chart, trips start increasing after 6am and peak at 6pm (hour 18). This makes perfect sense because people are finishing work and heading home or going out. After 6pm it gradually decreases until about 3-4am which has the lowest trips.

Busiest hour: 6 PM (18:00)

[IMAGE: Hourly distribution bar chart]

Daily Distribution:
Thursday is the busiest day but honestly the difference is not that big between weekdays. Friday and Saturday have slightly fewer trips which surprised me - I expected weekends to be busier. But I guess people in NYC use taxis more for work commutes than entertainment.

[IMAGE: Daily distribution bar chart]

Monthly Distribution:
May, October, November and December are the busiest months. July and August are slower which is interesting - maybe people are on vacation or using other transport in summer?

[IMAGE: Monthly distribution bar chart]

#### 3.1.3 Filter out the zero/negative values in fares, distance and tips

I checked for zeros and negatives:
- fare_amount: 84 zeros, 0 negatives - removed these
- tip_amount: 65,629 zeros, 0 negatives - kept because cash payments often have no recorded tip
- total_amount: 36 zeros, 0 negatives - removed these
- trip_distance: 3,600 zeros, 0 negatives - kept because same-zone trips can have 0 distance

I created a separate df_nonzero with only positive fare and total_amount for accurate analysis.

#### 3.1.4 Analyse the monthly revenue trends

The monthly revenue chart shows similar pattern to trip counts. May and Q4 months (Oct, Nov, Dec) have higher revenue. July-August dip is visible here too.

Total revenue varies from around $3.5M to $4.5M per month in our sample.

[IMAGE: Monthly revenue bar chart]

#### 3.1.5 Find the proportion of each quarter's revenue in the yearly revenue

Quarterly Revenue Split:
- Q1 (Jan-Mar): 23.8%
- Q2 (Apr-Jun): 26.8%
- Q3 (Jul-Sep): 22.7%
- Q4 (Oct-Dec): 26.7%

Q2 and Q4 are slightly higher but overall its fairly balanced across quarters. The Q3 dip matches our monthly observation about summer months being slower.

[IMAGE: Pie chart of quarterly revenue]

#### 3.1.6 Analyse and visualise the relationship between distance and fare amount

The scatter plot shows a strong positive relationship between trip distance and fare. This makes sense because fare is calculated based on distance traveled.

Correlation coefficient: 0.95 (after removing extreme outliers)

This is a very strong positive correlation which validates our data cleaning. Before cleaning outliers, correlation was only 0.054 which indicated data quality issues.

[IMAGE: Scatter plot distance vs fare]

#### 3.1.7 Analyse the relationship between fare/tips and trips/passengers

Duration vs Fare:
Correlation between trip duration and fare is 0.814. Strong positive relationship - longer trips cost more.

[IMAGE: Scatter plot duration vs fare]

Passenger Count vs Fare:
Correlation is only 0.046 which is basically no correlation. This makes sense because NYC taxi fares are not based on number of passengers - everyone pays the same whether 1 person or 4 people in the cab.

[IMAGE: Bar chart avg fare by passengers]

Distance vs Tip:
Correlation is 0.59 which is moderate positive. Longer trips tend to get higher tips but its not as strong as distance-fare relationship. Tips depend on many other factors like service quality.

[IMAGE: Scatter plot distance vs tip]

#### 3.1.8 Analyse the distribution of different payment types

Payment Type Distribution:
- Credit Card: 81.5% (majority of payments)
- Cash: 17.3%
- Dispute: 0.7%
- No Charge: 0.5%

Credit card is dominant which is good because tips are recorded only for card payments. Cash tips go unreported in the data.

[IMAGE: Pie chart payment types]

#### 3.1.9 Load the taxi zones shapefile and display it

I used geopandas to load the taxi_zones.shp file. It contains 263 taxi zones across NYC with their boundaries.

The GeoDataFrame has columns: OBJECTID, Shape_Leng, Shape_Area, zone, LocationID, borough, geometry

When I plotted it, I could see the outline of NYC with all the taxi zones marked.

[IMAGE: NYC taxi zones map outline]

#### 3.1.10 Merge the zone data with trips data

I merged the zones data with our trip data using PULocationID (pickup location) and LocationID from zones. This adds zone name and borough information to each trip.

After merge, I can now see which zone each trip started from, like "Upper East Side North" in Manhattan.

#### 3.1.11 Find the number of trips for each zone/location ID

Grouped data by PULocationID to count trips per zone.

Top 15 busiest zones (by pickup count):
1. JFK Airport: 15,434 trips
2. Upper East Side South: 13,851 trips
3. Midtown Center: 13,709 trips
4. Upper East Side North: 12,390 trips
5. Midtown East: 10,642 trips
6. LaGuardia Airport: 10,174 trips
7. Penn Station/Madison Sq West: 10,072 trips
8. Times Sq/Theatre District: 9,788 trips
9. Lincoln Square East: 9,632 trips
10. Murray Hill: 8,645 trips

Manhattan zones and both airports dominate the top positions which is expected.

#### 3.1.12 Add the number of trips for each zone to the zones dataframe

Merged the trip counts back to the GeoDataFrame so each zone polygon now has its trip count attached. This is needed for creating the heatmap.

#### 3.1.13 Plot a map of the zones showing number of trips

Created a choropleth map using the YlOrRd colormap. Darker colors = more trips.

The map clearly shows Manhattan is the darkest (busiest) area. JFK Airport is also visible as a hotspot. Outer boroughs like Staten Island are much lighter (fewer trips).

[IMAGE: NYC taxi zones heatmap by trip count]

#### 3.1.14 Conclude with results

Key findings from General EDA:
- 6 PM is the busiest hour (evening rush) with 20,667 trips in sample
- Thursday is busiest day but weekdays are fairly even
- Q2 and Q4 have slightly higher revenue (26.8% and 26.7%)
- Distance and fare are strongly correlated (0.945)
- Credit card payments are 81.5% of all payments
- Manhattan and airports dominate taxi usage
- JFK Airport is the top pickup zone with 15,434 trips

---

### 3.2 Detailed EDA: Insights and Strategies

#### 3.2.1 Identify slow routes by comparing average speeds on different routes

I calculated average speed for each route (pickup zone -> dropoff zone) at different hours.

Speed = Distance / Duration (converted to miles per hour)

The slowest routes had average speeds below 5 mph which is extremely slow - basically stuck in traffic. Many of these slow routes are in Manhattan during rush hours (4-7 PM).

Routes to/from airports during rush hour are particularly slow. JFK to Manhattan can take 2+ hours during peak traffic.

[IMAGE: Slowest routes table output]

#### 3.2.2 Calculate the hourly number of trips and identify the busy hours

The hourly trip distribution shows a clear pattern:
- Lowest: 4-5 AM (~1,500 trips in sample)
- Gradual increase from 6 AM
- Peak: 6 PM (~20,667 trips in sample)
- Gradual decrease after 8 PM

Busiest hour is 6 PM (hour 18) with approximately 20,667 trips in our sample.

[IMAGE: Hourly trips bar chart]

#### 3.2.3 Scale up the number of trips from above to find the actual number of trips

Since we sampled at 0.8% (frac=0.008), we need to divide by 0.008 to get actual estimates.

Top 5 Busiest Hours (Actual Estimated Trips for full year):
- Hour 18 (6PM): ~2,583,375 trips
- Hour 17 (5PM): ~2,471,625 trips
- Hour 19 (7PM): ~2,321,250 trips
- Hour 15 (3PM): ~2,289,875 trips
- Hour 16 (4PM): ~2,285,750 trips

So the afternoon-evening rush from 3-7 PM accounts for massive taxi demand.

#### 3.2.4 Compare hourly traffic on weekdays and weekends

Very interesting pattern here:

Weekdays: Sharp morning increase from 7 AM, stays high through day, peaks at 6 PM, drops after 9 PM

Weekends: Gradual increase, peaks later in the day (around 4-6 PM), but has MORE late night activity (11 PM - 2 AM) than weekdays

So weekends have more late night trips - probably people going to bars, restaurants, entertainment etc.

[IMAGE: Line chart weekday vs weekend hourly]

#### 3.2.5 Identify the top 10 zones with high hourly pickups and drops

Top 10 Pickup Zones:
1. Upper East Side North
2. Upper East Side South
3. Midtown Center
4. Penn Station/Madison Sq West
5. Lincoln Square East
6. Midtown East
7. Murray Hill
8. JFK Airport
9. East Village
10. Times Sq/Theatre District

Top 10 Dropoff Zones (similar but slightly different order):
1. Upper East Side North
2. Upper East Side South
3. Midtown Center
4. Penn Station/Madison Sq West
5. Lincoln Square East
6. Murray Hill
7. Midtown East
8. JFK Airport
9. East Village
10. Times Sq/Theatre District

Manhattan zones dominate both lists. JFK appears in top 10 for both pickup and dropoff.

#### 3.2.6 Find the ratio of pickups and dropoffs in each zone

High ratio zones (more pickups than dropoffs):
- These are zones people leave from - residential areas
- Upper East Side has high pickup ratio in morning

Low ratio zones (more dropoffs than pickups):
- These are destination zones - business/commercial areas
- Midtown and Financial District have low ratio during morning

This pattern reverses in the evening - business areas become pickup zones as people go home.

#### 3.2.7 Identify the top zones with high traffic during night hours

Night hours (11 PM to 5 AM) analysis:

Top Night Pickup Zones (11PM - 5AM):
1. East Village: 2,498 trips - bars and nightlife
2. JFK Airport: 2,330 trips - late flights
3. West Village: 2,020 trips
4. Clinton East: 1,649 trips
5. Lower East Side: 1,560 trips
6. Times Sq/Theatre District: 1,365 trips
7. Greenwich Village South: 1,353 trips
8. Penn Station/Madison Sq West: 1,129 trips
9. LaGuardia Airport: 993 trips
10. Midtown South: 975 trips

Top Night Dropoff Zones (11PM - 5AM):
1. East Village: 1,348 trips
2. Clinton East: 1,138 trips
3. Murray Hill: 1,004 trips
4. East Chelsea: 955 trips
5. Gramercy: 940 trips

Night pickups are concentrated in entertainment districts (East Village, West Village, Lower East Side) and airports. Dropoffs go to residential areas like Murray Hill and Gramercy.

#### 3.2.8 Find the revenue share for nighttime and daytime hours

Revenue Split:
- Night (11 PM - 5 AM): 12.2% of total revenue
- Day (6 AM - 10 PM): 87.8% of total revenue

Night hours contribute only about 12% of revenue despite being 7 hours (almost 30% of the day). This shows most taxi business happens during daytime and evening.

#### 3.2.9 For the different passenger counts, find the average fare per mile per passenger

Average Fare per Mile per Passenger:
- 1 passenger: $10.75/mile/passenger
- 2 passengers: $6.22/mile/passenger
- 3 passengers: $4.21/mile/passenger
- 4 passengers: $5.33/mile/passenger
- 5 passengers: $1.58/mile/passenger
- 6 passengers: $1.28/mile/passenger

As passengers increase, cost per person generally decreases. Sharing a cab makes economic sense. The 4-passenger case is slightly higher probably because 4-person trips might be longer distances like airport runs.

#### 3.2.10 Find the average fare per mile by hours of the day and by days of the week

By Hour:
Late night hours (11 PM - 4 AM) have slightly higher fare per mile. This could be because of overnight surcharge or less traffic meaning faster speeds = shorter duration for same distance.

Peak hours (4-7 PM) have moderate fare per mile despite congestion - traffic doesn't increase the per-mile rate.

By Day:
Fairly consistent across all days, around $3.40-3.60 per mile. Slight increase on weekends.

[IMAGE: Two bar charts - fare by hour and fare by day]

#### 3.2.11 Analyse the average fare per mile for the different vendors

Vendor 1 (Creative Mobile) and Vendor 2 (VeriFone) have nearly identical pricing patterns throughout the day. 

Both follow the same hourly trend - higher in late night, moderate during day. The difference between vendors is negligible (within 2-3%).

This suggests regulated pricing - taxis follow TLC rates regardless of vendor.

[IMAGE: Line chart vendor comparison by hour]

#### 3.2.12 Compare the fare rates of different vendors in a distance-tiered fashion

Distance Tiers:
- Short (0-2 miles): Avg $9.78/mile for Vendor 1, $17.74/mile for Vendor 2
- Medium (2-5 miles): Avg $6.37/mile for Vendor 1, $6.54/mile for Vendor 2
- Long (5+ miles): Avg $4.41/mile for Vendor 1, $4.50/mile for Vendor 2

Key insight: Short trips have much higher per-mile rate because of base fare and minimum fare charges. The base fare gets spread over fewer miles. Vendor 2 shows higher rates on short trips.

Long trips are more economical per mile. Airport trips (typically 10-20 miles) are better value for passengers.

Both vendors are similar for medium and long distances but differ on short trips.

[IMAGE: Grouped bar chart by tier and vendor]

#### 3.2.13 Analyse the tip percentages

Tip Percentage Analysis:

By Distance Tier:
- Short trips (0-2 mi): 22.4% average tip
- Medium trips (2-5 mi): 18.7% average tip
- Long trips (5+ mi): 16.5% average tip

Short trips get noticeably better tips - maybe passengers feel generous on quick rides or round up more.

By Passenger Count:
- 0 passengers (recorded): 20.7%
- 1 passenger: 20.7%
- 2 passengers: 19.7%
- 3 passengers: 18.8%
- 4 passengers: 17.2%
- 5 passengers: 20.8%
- 6 passengers: 20.7%

Tip percentages are fairly similar across passenger counts, hovering around 17-21%.

By Hour:
Tips are fairly consistent around 15-18% throughout the day. No major hourly patterns.

Low tip trips (< 10%) vs High tip trips (> 25%):
- Low tip trips have longer distance and higher fare on average
- High tip trips tend to be shorter trips
- This might be because percentage tips on high fares result in large absolute amounts

[IMAGE: Tip percentage by hour bar chart]

#### 3.2.14 Analyse the trends in passenger count

By Hour:
Average passengers per trip ranges from 1.3 to 1.5. Slightly higher at night (late night has more group travel from bars/parties).

By Day:
Weekend has slightly higher average passengers (1.45) compared to weekdays (1.35). Again, group activities on weekends.

[IMAGE: Two charts - passengers by hour and day]

#### 3.2.15 Analyse the variation of passenger counts across zones

Top zones with highest average passengers:
1. Zones near entertainment areas (2.1 avg passengers)
2. Airport zones (1.8 avg passengers) - families traveling together
3. Outer borough zones (1.6 avg passengers)

Manhattan business district zones have lower average passengers (1.2-1.3) - mostly solo commuters.

#### 3.2.16 Analyse the pickup/dropoff zones or times when extra charges are applied more frequently

Surcharge Frequency:
- extra: 61.9% of trips (avg $2.64)
- mta_tax: 99.1% of trips (avg $0.50)
- improvement_surcharge: 100% of trips (avg $1.00)
- congestion_surcharge: 92.4% of trips (avg $2.50)
- airport_fee_combined: 8.7% of trips (avg $1.62)

The "extra" charge varies by hour - higher during rush hour (4-7 PM) and late night (8 PM - 6 AM). This includes rush hour surcharge and overnight surcharge.

Airport fees apply only to airport trips (about 9% of all trips).

[IMAGE: Extra charges by hour bar chart]

---

## 4. Conclusions

### 4.1 Final Insights and Recommendations

#### 4.1.1 Recommendations to optimize routing and dispatching based on demand patterns and operational inefficiencies

So after looking at the data, here is what I found and why I recommend these things:

1. Avoid slow routes during rush hours
When I analyzed the route speeds, some routes had average speed below 10 mph. This is really slow and means drivers waste time in traffic. JFK to Manhattan routes are especially bad during 4-7pm. So I suggest using alternate routes or avoiding these times if possible.

2. Deploy more cabs during evening rush (5-7 PM)
From my hourly analysis, most trips happen between 5pm to 7pm. This makes sense because people are leaving work and going home. But early morning like 3-5am has very few trips. So it makes sense to have more cabs ready before 5pm and reduce at night.

3. Focus on Manhattan zones for pickups
The top pickup zones are almost all in Manhattan. Upper East Side, Midtown, Penn Station areas have highest demand. Airports also need cabs but the trips are less frequent. So dispatching should prioritize Manhattan during peak hours.

4. Different strategy for weekdays vs weekends
Weekday trips are mostly business related - morning commutes etc. Weekend trips are more for entertainment, bars, airports. Friday and Saturday nights have more late night trips. So cab positioning should change based on the day.

#### 4.1.2 Suggestions on strategically positioning cabs across different zones

Based on my analysis of trip patterns, here is what I think would work best:

1. Morning hours (7-10 AM) positioning
I saw that morning trips start from residential areas and go to business zones. So cabs should be positioned in Upper East Side, Upper West Side early morning. Penn Station and Grand Central also have high pickups - people arriving for work. This way drivers dont have to travel empty to find passengers.

2. Evening positioning is different
In the evening the flow reverses - people go from business to residential. Also many airport trips happen in evening as people catch flights. So cabs should be in Midtown and business areas before 5pm.

3. Seasonal changes matter
I noticed monthly patterns in the data. Summer has more airport trips probably because of vacations. December/holiday season has more shopping area trips. So the fleet positioning should adjust based on season.

4. Borough level strategy
Manhattan has like 70-80% of all trips based on my zone analysis. So most cabs should be in Manhattan during peak hours. But airports need dedicated cabs for consistent service. Outer boroughs have less demand but some cabs should be there too.

5. Night hours (11PM to 5AM)
Night only has about 12% of revenue based on my calculation. So fleet can be reduced significantly at night. But keep cabs near bars/clubs in Manhattan and at airports. Late night travelers still need reliable service.

#### 4.1.3 Propose data-driven adjustments to the pricing strategy

After analyzing fares, tips and surcharges, here are my recommendations:

1. Dynamic pricing based on time of day
I saw that fare per mile varies by hour in my analysis. Peak hours (5-7pm) have high demand so higher rates make sense. Early morning (3-5am) has low demand, maybe offer slight discounts. This balances supply and demand better.

2. Distance based pricing tiers
My tiered analysis showed short trips have higher per-mile cost. This is because of base fare and minimum charges. For long trips (like airport), per-mile rate is lower. So maybe offer package deals for long distance airport trips. This can attract more customers who might use rideshare otherwise.

3. Stay competitive with other vendors
I compared Vendor 1 and Vendor 2 fares in my analysis. They are pretty similar but small differences exist. For common routes, matching competitor rates is important. Airport trips can have premium pricing since taxi is more reliable.

4. Tips analysis insight
Credit card payments had higher tip percentages in my analysis. So encouraging card payments in the app would benefit drivers. Showing suggested tip amounts also helps.

5. Be transparent about surcharges
92% of trips have congestion surcharge based on my data. Customers should see this clearly in the fare breakdown. Airport fees and MTA tax should be shown upfront too. Transparency builds trust with customers.

---

Thank you!
