# Interim Report
## Project Overview

This solo project explores whether past purchases can help predict if a customer will buy again any new order within 30 days and which product categories they might buy next. These predictions could help an online store decide when to reach out and which categories to recommend. My project can help an online store make two decisions: which shoppers might come back soon (or who is the potential customer) , and which product categories to show them.

My original proposal compares two e-commerce datasets. I’m starting with Olist to build and test the workflow on one dataset before applying it to the second.

## Data

I downloaded the [Brazilian E-Commerce Public Dataset by Olist](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce) from Kaggle.

I inspected `olist_orders_dataset.csv` and found 99,441 order records. The purchase dates range from September 4, 2016 to October 17, 2018.

## Exploratory Data Analysis

I counted the non-empty order IDs in Excel and excluded the header, giving 99,441 order records. I used `MIN` and `MAX` on `order_purchase_timestamp` to find the earliest and latest purchase dates: September 4, 2016 and October 17, 2018.

## Methods
For each prediction date, I plan to use the previous 90 days of orders to summarize each customer’s purchase history. I’ll record how recently they ordered, how many orders they placed, and how much they spent. I’ll then check whether they place another order in the 30 days starting on the prediction date. If the customer placed an order in that window, their outcome is 1. Otherwise, it’s 0. That yes-or-no outcome is what the model will learn to predict.

I’ll use earlier customer snapshots to train a logistic regression model and later snapshots to test it. As a baseline, I’ll find the most common outcome in the training data and predict it for every customer in the test data. For example, if most customers in the training data did not buy again, the baseline will predict no repurchase for everyone. I’ll compare both methods on the same test data.

On the same later test data, I’ll compare both methods using precision, recall, and F1. Precision measures how often a predicted repeat purchase actually happens. Recall measures how many actual repeat buyers the method catches. F1 combines both into one score.

I plan to recommend the five most frequently purchased product categories in the earlier training data. I’ll compare that list with the categories each customer actually bought in the 30 days starting on the prediction date. For customers who bought again, I’ll use Precision@5 to measure how many of the five recommendations matched and Recall@5 to measure what share of the categories they bought appeared in the list.

### Planned SQL Schema

- `customers` — Maps `customer_id` to `customer_unique_id` so I can identify the same shopper across orders.
- `orders` — Stores one row per order, including `order_id`, `customer_id`, purchase time, and order status.
- `order_items` — Stores one row per item in an order. It links to `orders` through `order_id` and to `products` through `product_id`.
- `products` — Maps `product_id` to its product category for recommendations.
  
## Progress Against the Plan

- **Completed:** I created the GitHub repository and milestone, downloaded the Olist dataset, and checked the order count and purchase date range in Excel.
- **In progress:** I’m exploring the Olist files to understand how customers, orders, and order items are linked.
- **Still to do:** I’ll draft the SQL schema, build and test the repurchase model and category recommendations, and then apply the workflow to the second dataset.

## Challenges and Risks

If I use `customer_id` alone, I may miss repeat purchases. I plan to join the orders and customers files on `customer_id` and use `customer_unique_id` to group orders by shopper. I’ll check the join before using it to create repurchase labels.

## Remaining Plan

- **Dec 7:** Draft the SQL schema, load the Olist files, and check that I can link a shopper to their orders and order items.
- **Dec 8:** Use earlier orders to train a repurchase model and build a top-five category recommendation. Compare the model with the baseline and evaluate both tasks on later orders.
- **Dec 9:** Rerun the workflow, document the results and limitations, and prepare the final submission. Record the status of the second dataset and any other unfinished proposal items.
