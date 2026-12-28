# Smart Reorder for Ladle

## Problem
Customers on Ladle, a food delivery app, spend too long deciding what to order. Most people reorder the same few dishes, but they have to search for the restaurant and rebuild the basket every time, and many give up before checking out.

## Users
Regular customers who order at least twice a month, mostly on mobile around lunch and dinner time.

## Solution
Use an LLM to suggest a ready-made basket on the home screen based on past orders, time of day and which restaurants are open, with a short "why this suggestion" note under each item. Customers can add the whole basket to the cart in one tap.

## Requirements
- Suggested basket on the home screen for signed-in customers
- Generate a suggestion in under 2 seconds
- Show a one-line reason for each item
- Hide items that are sold out or from closed restaurants

## Timeline
Build in Q1, ship to everyone in Q2.
