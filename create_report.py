from docx import Document
from docx.shared import Inches, Pt
from docx.enum.text import WD_ALIGN_PARAGRAPH

# Create document
doc = Document()

# Title
title = doc.add_heading('Report: Optimising NYC Taxi Operations', 0)
title.alignment = WD_ALIGN_PARAGRAPH.CENTER

doc.add_paragraph('Include your visualisations, analysis, results, insights, and outcomes. Explain your methodology and approach to the tasks.')
doc.add_paragraph()

# Section 1
doc.add_heading('1. Data Preparation', level=1)
doc.add_heading('1.1 Loading the dataset', level=2)
doc.add_heading('1.1.1 Sample the data and combine the files', level=3)

doc.add_paragraph('''So the first thing I did was check how much data we are dealing with. When I loaded just January 2023 file, it had around 3 million rows. If I multiply that by 12 months, we are looking at roughly 36 million entries which is way too much to handle on a normal laptop.

The assignment mentioned using 5% sampling but even that was giving around 1.8 million rows. So after discussing in the daily doubt session with Umang, I used a 0.8% sampling fraction (frac=0.008) which gave me around 293,000 rows. This is within the recommended 250K-300K range.

My approach was to sample by date AND hour, not just hour. This is because if I only sample by hour, I might miss daily patterns. For example Monday 6pm could be different from Friday 6pm. By sampling each date's each hour separately, I preserve both hourly and daily patterns in the data.

I went through all 12 parquet files one by one, extracted date and hour from pickup datetime, and then sampled 0.8% from each hour of each date. Finally combined everything into one dataframe and saved as CSV.''')

doc.add_paragraph('[IMAGE: Output showing total sampled rows and file list]')
doc.add_paragraph()

# Section 2
doc.add_heading('2. Data Cleaning', level=1)
doc.add_heading('2.1 Fixing Columns', level=2)
doc.add_heading('2.1.1 Fix the index', level=3)

doc.add_paragraph('I skipped this step initially and came back to it later after understanding the data better. The default index from pandas was fine for my analysis.')

doc.add_heading('2.1.2 Combine the two airport_fee columns', level=3)

doc.add_paragraph('''This was interesting. When I checked the data, I found two columns - "Airport_fee" and "airport_fee" (different capitalization). Initially I thought maybe these are different things but when I checked them:

- Airport_fee had around 19,466 non-null entries
- airport_fee had around 277,085 non-null entries
- There was ZERO intersection between them (no row had both values)

So basically what happened is the column got split into two somehow during the original data processing. Since there is no overlap, I simply combined them using fillna - if Airport_fee is empty, use airport_fee value. I created a new column called "airport_fee_combined" which has all the values properly.''')

doc.add_paragraph('[IMAGE: Output showing Non_null and Null entries for both columns]')

doc.add_heading('2.2 Handling Missing Values', level=2)
doc.add_heading('2.2.1 Find the proportion of missing values in each column', level=3)

doc.add_paragraph('''When I checked for missing values, I found something interesting:
- passenger_count: 10,182 missing (3.36%)
- RatecodeID: 10,182 missing (3.36%)
- store_and_fwd_flag: 10,182 missing (3.36%)
- congestion_surcharge: 10,182 missing (3.36%)
- airport_fee_combined: 10,182 missing (3.36%)

All of them have exactly the same number! So I checked if these are the same rows and yes, all 5 columns are null in the exact same 10,182 rows. This means something went wrong during data collection for these specific trips.''')

doc.add_paragraph('[IMAGE: Missing values output]')

doc.add_heading('2.2.2 Handling missing values in passenger_count', level=3)

doc.add_paragraph('''Since all the missing values are in the same rows across multiple columns, I decided to drop these rows entirely. Imputing passenger count with mode or median would not be accurate since we dont know if it was 1 person or 4 people. Better to remove these ambiguous entries.

After removing: Data went from ~303K rows to ~293K rows.''')

doc.add_heading('2.2.3 Handle missing values in RatecodeID', level=3)

doc.add_paragraph('After removing the rows with missing passenger_count, RatecodeID also had zero missing values now since they were in the same rows. So no additional handling needed.')

doc.add_heading('2.2.4 Impute NaN in congestion_surcharge', level=3)

doc.add_paragraph('Same as above - all missing values were removed when we handled passenger_count. Zero missing values remaining.')

doc.add_heading('2.3 Handling Outliers and Standardising Values', level=2)
doc.add_heading('2.3.1 Check outliers in payment type, trip distance and tip amount columns', level=3)

doc.add_paragraph('''First I made boxplots to visualize the outliers in trip_distance, fare_amount, trip_duration and tip_amount. The plots showed a LOT of outliers - there were some trips showing 100+ miles distance and fares of 500+ dollars.

Then I identified and removed these outliers:
- trip_distance ~0 but fare > 300: 6 rows (error in recording)
- trip_distance > 70 miles: 5 rows (too far for NYC taxi)
- payment_type = 0: 0 rows (invalid but none found)
- trip_duration > 2000 minutes: 1 row (more than 33 hours - not possible)
- fare_amount > 400: 7 rows (extremely high fares)

Total outliers removed: Around 19 rows. After cleaning, I had approximately 293,000 clean rows to work with.''')

doc.add_paragraph('[IMAGE: Boxplots showing outliers before cleaning]')

# Section 3
doc.add_heading('3. Exploratory Data Analysis', level=1)
doc.add_heading('3.1 General EDA: Finding Patterns and Trends', level=2)
doc.add_heading('3.1.1 Classify variables into categorical and numerical', level=3)

doc.add_paragraph('''I categorized the variables as follows:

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
- pickup_hour, day_of_week, month''')

doc.add_heading('3.1.2 Analyse the distribution of taxi pickups by hours, days of the week, and months', level=3)

doc.add_paragraph('''Hourly Distribution:
Looking at the bar chart, trips start increasing after 6am and peak at 6pm (hour 18). This makes perfect sense because people are finishing work and heading home or going out. After 6pm it gradually decreases until about 3-4am which has the lowest trips.

Busiest hour: 6 PM (18:00) with 20,667 trips in our sample''')

doc.add_paragraph('[IMAGE: Hourly distribution bar chart]')

doc.add_paragraph('''Daily Distribution:
Thursday is the busiest day but honestly the difference is not that big between weekdays. Friday and Saturday have slightly fewer trips which surprised me - I expected weekends to be busier. But I guess people in NYC use taxis more for work commutes than entertainment.''')

doc.add_paragraph('[IMAGE: Daily distribution bar chart]')

doc.add_paragraph('''Monthly Distribution:
May and October are the busiest months. July, August and September are slower which is interesting - maybe people are on vacation or using other transport in summer?''')

doc.add_paragraph('[IMAGE: Monthly distribution bar chart]')

doc.add_heading('3.1.3 Filter out the zero/negative values in fares, distance and tips', level=3)

doc.add_paragraph('''I checked for zeros and negatives:
- fare_amount: 84 zeros, 0 negatives - removed these
- tip_amount: 65,629 zeros, 0 negatives - kept because cash payments often have no recorded tip
- total_amount: 36 zeros, 0 negatives - removed these
- trip_distance: 3,600 zeros, 0 negatives - kept because same-zone trips can have 0 distance

I created a separate df_nonzero with only positive fare and total_amount for accurate analysis.''')

doc.add_heading('3.1.4 Analyse the monthly revenue trends', level=3)

doc.add_paragraph('''The monthly revenue chart shows similar pattern to trip counts. May and October have higher revenue. July-September dip is visible here too.

Total monthly revenue ranges from around $615K (February) to $796K (October) in our sample.''')

doc.add_paragraph('[IMAGE: Monthly revenue bar chart]')

doc.add_heading('3.1.5 Find the proportion of each quarter\'s revenue in the yearly revenue', level=3)

doc.add_paragraph('''Quarterly Revenue Split:
- Q1 (Jan-Mar): 23.8%
- Q2 (Apr-Jun): 26.8%
- Q3 (Jul-Sep): 22.7%
- Q4 (Oct-Dec): 26.7%

Q2 and Q4 are slightly higher but overall its fairly balanced across quarters. The Q3 dip matches our monthly observation about summer months being slower.''')

doc.add_paragraph('[IMAGE: Pie chart of quarterly revenue]')

doc.add_heading('3.1.6 Analyse and visualise the relationship between distance and fare amount', level=3)

doc.add_paragraph('''The scatter plot shows a strong positive relationship between trip distance and fare. This makes sense because fare is calculated based on distance traveled.

Correlation coefficient: 0.945 (after removing extreme outliers)

This is a very strong positive correlation which validates our data cleaning. Before cleaning outliers, correlation was only 0.054 which indicated data quality issues.''')

doc.add_paragraph('[IMAGE: Scatter plot distance vs fare]')

doc.add_heading('3.1.7 Analyse the relationship between fare/tips and trips/passengers', level=3)

doc.add_paragraph('''Duration vs Fare:
Correlation between trip duration and fare is 0.814. Strong positive relationship - longer trips cost more.''')

doc.add_paragraph('[IMAGE: Scatter plot duration vs fare]')

doc.add_paragraph('''Passenger Count vs Fare:
Correlation is only 0.046 which is basically no correlation. This makes sense because NYC taxi fares are not based on number of passengers - everyone pays the same whether 1 person or 4 people in the cab.''')

doc.add_paragraph('[IMAGE: Bar chart avg fare by passengers]')

doc.add_paragraph('''Distance vs Tip:
Correlation is 0.59 which is moderate positive. Longer trips tend to get higher tips but its not as strong as distance-fare relationship. Tips depend on many other factors like service quality.''')

doc.add_paragraph('[IMAGE: Scatter plot distance vs tip]')

doc.add_heading('3.1.8 Analyse the distribution of different payment types', level=3)

doc.add_paragraph('''Payment Type Distribution:
- Credit Card: 81.5% (majority of payments) - 238,795 trips
- Cash: 17.3% - 50,809 trips
- Dispute: 0.7% - 2,185 trips
- No Charge: 0.5% - 1,389 trips

Credit card is dominant which is good because tips are recorded only for card payments. Cash tips go unreported in the data.''')

doc.add_paragraph('[IMAGE: Pie chart payment types]')

doc.add_heading('3.1.9 Load the taxi zones shapefile and display it', level=3)

doc.add_paragraph('''I used geopandas to load the taxi_zones.shp file. It contains 263 taxi zones across NYC with their boundaries.

The GeoDataFrame has columns: OBJECTID, Shape_Leng, Shape_Area, zone, LocationID, borough, geometry

When I plotted it, I could see the outline of NYC with all the taxi zones marked.''')

doc.add_paragraph('[IMAGE: NYC taxi zones map outline]')

doc.add_heading('3.1.10 Merge the zone data with trips data', level=3)

doc.add_paragraph('''I merged the zones data with our trip data using PULocationID (pickup location) and LocationID from zones. This adds zone name and borough information to each trip.

After merge, I can now see which zone each trip started from, like "Upper East Side North" in Manhattan.''')

doc.add_heading('3.1.11 Find the number of trips for each zone/location ID', level=3)

doc.add_paragraph('''Grouped data by PULocationID to count trips per zone.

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

Manhattan zones and both airports dominate the top positions which is expected.''')

doc.add_heading('3.1.12 Add the number of trips for each zone to the zones dataframe', level=3)

doc.add_paragraph('Merged the trip counts back to the GeoDataFrame so each zone polygon now has its trip count attached. This is needed for creating the heatmap.')

doc.add_heading('3.1.13 Plot a map of the zones showing number of trips', level=3)

doc.add_paragraph('''Created a choropleth map using the YlOrRd colormap. Darker colors = more trips.

The map clearly shows Manhattan is the darkest (busiest) area. JFK and LaGuardia airports are also visible as hotspots. Outer boroughs like Staten Island are much lighter (fewer trips).''')

doc.add_paragraph('[IMAGE: NYC taxi zones heatmap by trip count]')

doc.add_heading('3.1.14 Conclude with results', level=3)

doc.add_paragraph('''Key findings from General EDA:
- 6 PM is the busiest hour (evening rush) with 20,667 trips in sample
- Thursday is busiest day but weekdays are fairly even
- Q2 and Q4 have slightly higher revenue (26.8% and 26.7%)
- Distance and fare are strongly correlated (0.945)
- Credit card payments are 81.5% of all payments
- Manhattan and airports dominate taxi usage
- JFK Airport is the top pickup zone with 15,434 trips''')

# Section 3.2
doc.add_heading('3.2 Detailed EDA: Insights and Strategies', level=2)
doc.add_heading('3.2.1 Identify slow routes by comparing average speeds on different routes', level=3)

doc.add_paragraph('''I calculated average speed for each route (pickup zone -> dropoff zone) at different hours.

Speed = Distance / Duration (converted to miles per hour)

The slowest routes had average speeds below 0.2 mph which means they were basically stuck in traffic or waiting. Many of these slow routes are in Manhattan during rush hours (4-7 PM).

Some examples of slowest routes:
- Zone 260 to 129 at 5PM: 0.04 mph
- Zone 264 to 237 at 3PM: 0.04 mph

Routes to/from airports during rush hour are particularly slow.''')

doc.add_paragraph('[IMAGE: Slowest routes table output]')

doc.add_heading('3.2.2 Calculate the hourly number of trips and identify the busy hours', level=3)

doc.add_paragraph('''The hourly trip distribution shows a clear pattern:
- Lowest: 4-5 AM (~1,500 trips in sample)
- Gradual increase from 6 AM
- Peak: 6 PM (~20,667 trips in sample)
- Gradual decrease after 8 PM

Busiest hour is 6 PM (hour 18) with approximately 20,667 trips in our sample.''')

doc.add_paragraph('[IMAGE: Hourly trips bar chart]')

doc.add_heading('3.2.3 Scale up the number of trips from above to find the actual number of trips', level=3)

doc.add_paragraph('''Since we sampled at 0.8% (frac=0.008), we need to divide by 0.008 to get actual estimates.

Top 5 Busiest Hours (Actual Estimated Trips for full year):
- Hour 18 (6PM): ~2,583,375 trips
- Hour 17 (5PM): ~2,471,625 trips
- Hour 19 (7PM): ~2,321,250 trips
- Hour 15 (3PM): ~2,289,875 trips
- Hour 16 (4PM): ~2,285,750 trips

So the afternoon-evening rush from 3-7 PM accounts for massive taxi demand.''')

doc.add_heading('3.2.4 Compare hourly traffic on weekdays and weekends', level=3)

doc.add_paragraph('''Very interesting pattern here:

Weekdays: Sharp morning increase from 7 AM, stays high through day, peaks at 6 PM, drops after 9 PM

Weekends: Gradual increase, peaks later in the day (around 4-6 PM), but has MORE late night activity (11 PM - 2 AM) than weekdays

So weekends have more late night trips - probably people going to bars, restaurants, entertainment etc.''')

doc.add_paragraph('[IMAGE: Line chart weekday vs weekend hourly]')

doc.add_heading('3.2.5 Identify the top 10 zones with high hourly pickups and drops', level=3)

doc.add_paragraph('''Top 10 Pickup Zones:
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

Top 10 Dropoff Zones:
1. Upper East Side North: 13,103 trips
2. Upper East Side South: 12,343 trips
3. Midtown Center: 11,496 trips
4. Times Sq/Theatre District: 8,911 trips
5. Murray Hill: 8,743 trips
6. Midtown East: 8,397 trips
7. Lincoln Square East: 8,323 trips
8. Upper West Side South: 8,149 trips
9. Lenox Hill West: 7,646 trips
10. East Chelsea: 7,493 trips

Manhattan zones and airports dominate both lists.''')

doc.add_heading('3.2.6 Find the ratio of pickups and dropoffs in each zone', level=3)

doc.add_paragraph('''High ratio zones (more pickups than dropoffs):
- Zone 70: ratio 8.2 (mostly departures)
- JFK Airport (132): ratio 4.7 (people leaving airport)
- LaGuardia Airport (138): ratio 2.9

Low ratio zones (more dropoffs than pickups):
- Some zones have 0 pickups but some dropoffs
- These are destination-only zones

This pattern varies by time of day - business areas become pickup zones in evening as people go home.''')

doc.add_heading('3.2.7 Identify the top zones with high traffic during night hours', level=3)

doc.add_paragraph('''Night hours (11 PM to 5 AM) analysis - Total night trips: 34,673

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

Night pickups are concentrated in entertainment districts and airports. Dropoffs go to residential areas.''')

doc.add_heading('3.2.8 Find the revenue share for nighttime and daytime hours', level=3)

doc.add_paragraph('''Revenue Split:
- Night (11 PM - 5 AM): $1,027,554.35 (12.2% of total revenue)
- Day (6 AM - 10 PM): $7,421,096.95 (87.8% of total revenue)
- Total: $8,448,651.30

Night hours contribute only about 12% of revenue despite being 7 hours (almost 30% of the day). This shows most taxi business happens during daytime and evening.''')

doc.add_heading('3.2.9 For the different passenger counts, find the average fare per mile per passenger', level=3)

doc.add_paragraph('''Average Fare per Mile per Passenger:
- 1 passenger: $10.75/mile/passenger
- 2 passengers: $6.22/mile/passenger
- 3 passengers: $4.21/mile/passenger
- 4 passengers: $5.33/mile/passenger
- 5 passengers: $1.58/mile/passenger
- 6 passengers: $1.28/mile/passenger

As passengers increase, cost per person generally decreases. Sharing a cab makes economic sense. The 4-passenger case is slightly higher probably because 4-person trips might be longer distances like airport runs.''')

doc.add_heading('3.2.10 Find the average fare per mile by hours of the day and by days of the week', level=3)

doc.add_paragraph('''By Hour:
Late night hours (11 PM - 4 AM) have slightly higher fare per mile. This could be because of overnight surcharge or less traffic meaning faster speeds = shorter duration for same distance.

Peak hours (4-7 PM) have moderate fare per mile despite congestion - traffic doesn't increase the per-mile rate.

By Day:
Fairly consistent across all days. Slight variation but nothing major.''')

doc.add_paragraph('[IMAGE: Two bar charts - fare by hour and fare by day]')

doc.add_heading('3.2.11 Analyse the average fare per mile for the different vendors', level=3)

doc.add_paragraph('''Vendor 1 (Creative Mobile) and Vendor 2 (VeriFone) have similar pricing patterns throughout the day.

Both follow the same hourly trend - higher in late night, moderate during day. The difference between vendors is small.

This suggests regulated pricing - taxis follow TLC rates regardless of vendor.''')

doc.add_paragraph('[IMAGE: Line chart vendor comparison by hour]')

doc.add_heading('3.2.12 Compare the fare rates of different vendors in a distance-tiered fashion', level=3)

doc.add_paragraph('''Distance Tiers:
- Short (0-2 miles): Avg $9.78/mile for Vendor 1, $17.74/mile for Vendor 2
- Medium (2-5 miles): Avg $6.37/mile for Vendor 1, $6.54/mile for Vendor 2
- Long (5+ miles): Avg $4.41/mile for Vendor 1, $4.50/mile for Vendor 2

Key insight: Short trips have much higher per-mile rate because of base fare and minimum fare charges. The base fare gets spread over fewer miles. Vendor 2 shows higher rates on short trips.

Long trips are more economical per mile. Airport trips (typically 10-20 miles) are better value for passengers.

Both vendors are similar for medium and long distances but differ on short trips.''')

doc.add_paragraph('[IMAGE: Grouped bar chart by tier and vendor]')

doc.add_heading('3.2.13 Analyse the tip percentages', level=3)

doc.add_paragraph('''Tip Percentage Analysis:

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
Tips are fairly consistent around 17-22% throughout the day. Slightly lower during early morning (4-6 AM).

Low tip trips (< 10%): 77,894 trips
High tip trips (> 25%): 130,903 trips

Comparison of Low vs High Tip Trips:
- Low tip trips have longer distance (3.77 mi avg) and higher fare ($21.60 avg)
- High tip trips tend to be shorter (2.28 mi avg) with lower fare ($14.39 avg)
- This might be because percentage tips on high fares result in large absolute amounts so people cap their tips''')

doc.add_paragraph('[IMAGE: Tip percentage by hour bar chart]')

doc.add_heading('3.2.14 Analyse the trends in passenger count', level=3)

doc.add_paragraph('''By Hour:
Average passengers per trip ranges from 1.3 to 1.5. Slightly higher at night (late night has more group travel from bars/parties).

By Day:
Weekend has slightly higher average passengers compared to weekdays. Again, group activities on weekends.''')

doc.add_paragraph('[IMAGE: Two charts - passengers by hour and day]')

doc.add_heading('3.2.15 Analyse the variation of passenger counts across zones', level=3)

doc.add_paragraph('''Top zones with highest average passengers:
1. Zones near entertainment areas (higher avg passengers)
2. Airport zones - families traveling together
3. Outer borough zones

Manhattan business district zones have lower average passengers (mostly solo commuters).

Example zones with avg passengers:
- Newark Airport: 1.60 avg
- Arrochar/Fort Wadsworth: 2.00 avg
- Baisley Park: 1.40 avg''')

doc.add_heading('3.2.16 Analyse the pickup/dropoff zones or times when extra charges are applied more frequently', level=3)

doc.add_paragraph('''Surcharge Frequency:
- extra: 61.9% of trips (avg $2.64)
- mta_tax: 99.1% of trips (avg $0.50)
- improvement_surcharge: 100.0% of trips (avg $1.00)
- congestion_surcharge: 92.4% of trips (avg $2.50)
- airport_fee_combined: 8.7% of trips (avg $1.62)

The "extra" charge varies by hour - higher during rush hour (4-7 PM) and late night (8 PM - 6 AM). This includes rush hour surcharge and overnight surcharge. The chart shows extra charges peak around 5-6 PM and again at 5-6 AM.

Airport fees apply only to airport trips (about 9% of all trips).''')

doc.add_paragraph('[IMAGE: Extra charges by hour bar chart]')

# Section 4
doc.add_heading('4. Conclusions', level=1)
doc.add_heading('4.1 Final Insights and Recommendations', level=2)
doc.add_heading('4.1.1 Recommendations to optimize routing and dispatching based on demand patterns and operational inefficiencies', level=3)

doc.add_paragraph('''So after looking at the data, here is what I found and why I recommend these things:

1. Avoid slow routes during rush hours
When I analyzed the route speeds, some routes had average speed below 0.2 mph which is basically stuck. JFK to Manhattan routes are especially bad during 4-7pm. So I suggest using alternate routes or avoiding these times if possible.

2. Deploy more cabs during evening rush (3-7 PM)
From my hourly analysis, most trips happen between 3pm to 7pm with peak at 6pm (20,667 trips in sample). This makes sense because people are leaving work and going home. But early morning like 3-5am has very few trips (~1,500). So it makes sense to have more cabs ready before 3pm and reduce at night.

3. Focus on airports and Manhattan zones for pickups
JFK Airport is actually the #1 pickup zone with 15,434 trips, followed by Upper East Side South and Midtown Center. So dispatching should prioritize airports and Manhattan during peak hours.

4. Different strategy for weekdays vs weekends
Weekday trips are mostly business related - morning commutes etc. Weekend trips are more for entertainment, bars, airports. Friday and Saturday nights have more late night trips. So cab positioning should change based on the day.''')

doc.add_heading('4.1.2 Suggestions on strategically positioning cabs across different zones', level=3)

doc.add_paragraph('''Based on my analysis of trip patterns, here is what I think would work best:

1. Morning hours (7-10 AM) positioning
I saw that morning trips start from residential areas and go to business zones. So cabs should be positioned in Upper East Side, Upper West Side early morning. Penn Station and Grand Central also have high pickups - people arriving for work. This way drivers dont have to travel empty to find passengers.

2. Evening positioning is different
In the evening the flow reverses - people go from business to residential. Also many airport trips happen in evening as people catch flights. So cabs should be in Midtown and business areas before 5pm.

3. Seasonal changes matter
I noticed monthly patterns in the data. May and October are busiest. Summer (Jul-Sep) has fewer trips probably because of vacations. So the fleet positioning should adjust based on season.

4. Borough level strategy
Manhattan and airports dominate taxi usage. JFK alone has 15,434 pickups. So most cabs should be in Manhattan during peak hours. But airports need dedicated cabs for consistent service. Outer boroughs have less demand but some cabs should be there too.

5. Night hours (11PM to 5AM)
Night only has about 12% of revenue ($1.03M out of $8.45M). So fleet can be reduced significantly at night. But keep cabs near bars/clubs (East Village, West Village) and at airports (JFK had 2,330 night pickups). Late night travelers still need reliable service.''')

doc.add_heading('4.1.3 Propose data-driven adjustments to the pricing strategy', level=3)

doc.add_paragraph('''After analyzing fares, tips and surcharges, here are my recommendations:

1. Dynamic pricing based on time of day
I saw that fare per mile varies by hour in my analysis. Peak hours (3-7pm) have high demand so higher rates make sense. Early morning (3-5am) has low demand, maybe offer slight discounts. This balances supply and demand better.

2. Distance based pricing tiers
My tiered analysis showed short trips have much higher per-mile cost ($9.78-17.74/mile for 0-2 mi trips). This is because of base fare and minimum charges. For long trips (like airport), per-mile rate is lower ($4.41-4.50/mile for 5+ mi). So maybe offer package deals for long distance airport trips. This can attract more customers who might use rideshare otherwise.

3. Stay competitive with other vendors
I compared Vendor 1 and Vendor 2 fares in my analysis. They are similar for medium and long trips but differ on short trips. For common routes, matching competitor rates is important.

4. Tips analysis insight
Short trips get better tips (22.4% vs 16.5% for long). Credit card payments (81.5% of trips) allow tip recording. So encouraging card payments in the app would benefit drivers. Showing suggested tip amounts also helps.

5. Be transparent about surcharges
92.4% of trips have congestion surcharge (avg $2.50). Customers should see this clearly in the fare breakdown. Airport fees and MTA tax should be shown upfront too. Transparency builds trust with customers.''')

doc.add_paragraph()
doc.add_paragraph('Thank you!')

# Save
doc.save('NYC_Taxi_Report.docx')
print("Report saved successfully as NYC_Taxi_Report.docx")
