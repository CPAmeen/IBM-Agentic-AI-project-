
# EV Data Insights Dashboard - Plan

## Task 1: Data Preparation
- [x] Import required libraries
- [x] Load dataset using Pandas
- [x] Create DataFrame using NumPy
- [x] Handle missing/null values
- [x] Remove duplicate records
- [x] Clean column names and text values
- [x] Fix incorrect data types

## Task 2: Page 1 -  Target Audience
Create visualizations for:
- [x] Group by `city_tier`
- [x] Group by `age_group`
- [x] Group by `annual_income`
- [x] Group by `primary_usage`
- [x] delete `remove rest of the unnecessary features`
- [x] create `Dominant / Modal segment callout`
- [x] create `Weighted mean or median KPI badge`

Page title: Target Audience

## Task 3: Page 2 - Motivation to Buy
Create visualizations for:
- [x] Group by `home_charging_availability`
- [x] Group by `primary_adoption_driver`
- [x] Group by `petrol_price`
- [x] Group by `fast_charging_time_hours`
- [x] Group by `battery_capacity`
- [x] delete `remove rest of the unnecessary features`
- [x] create `Multi-Dimensional Bubble Chart (Scatter Plot with Size & Color Encoding)`

Page title: Motivation to Buy

## Task 4: Page 3 - Vehicle Analysis
Create visualizations for:
- [x] Group by `manufacturer`
- [x] Group by `model_name`
- [x] Group by `vehicle_category`
- [x] delete `remove rest of the unnecessary features`
- [x] create `Treemap`
Page title: Vehicle Analysis

## Task 5: Page 4 - Market Trends
Create visualizations for:
- [x] Analyze by `year`
- [x] Analyze by `state`
- [x] Analyze by `city`
- [x] Analyze `ex_showroom_price`
- [x] delete `remove rest of the unnecessary features`
- [x] create `Animated Bubble Map (or Faceted Line Chart)`
- [x] Identify yearly price trends
- [x] Compare prices across states and cities

Page title: Market Trends


## Task 6: Battery Capacity & Driving Range vs. Sales
Question: Is there more sales if battery- capacity and driving range increase?
Create visualizations for:
- [x] Analyze by `battery_capacity`
- [x] Analyze by `driving_range`
- [x] Analyze sales volume (`record_id` count)
- [x] delete `remove rest of the unnecessary features`
- [x] create `2D Heatmap / Binned Bubble Matrix (or Side-by-Side Bar/Line Charts)`
- [x] Check if sales increase with higher battery capacity and driving range

## Task 7: Price Range vs. Primary Usage
Question: Which price range is suitable for which primary usage?
Create visualizations for:
- [x] Analyze `ex_showroom_price` (binned into price ranges)
- [x] Analyze by `primary_usage`
- [x] delete `remove rest of the unnecessary features`
- [x] create `100% Stacked Bar Chart (or Box/Violin Plot)`
- [x] Match suitable price ranges to each primary usage


## Task 8: Final Output
- [x] Organize all visualizations
- [x] Add chart titles and labels
- [x] Export cleaned dataset as CSV
- [x] Prepare final dashboard — task8_dashboard.py (run: python task8_dashboard.py → http://127.0.0.1:8050)
