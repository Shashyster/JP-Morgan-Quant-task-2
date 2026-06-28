cat > README.md << 'EOF'
# Natural Gas Contract Pricing Model
### JPMorgan Chase Quantitative Research Virtual Experience — Task 2

---

## Table of Contents
1. Project Overview
2. Background & Motivation
3. How Natural Gas Storage Trading Works
4. Project Structure
5. Dependencies
6. Data
7. The Pricing Function
8. Cash Flow Breakdown
9. Test Cases & Results
10. How to Run
11. Key Concepts & Glossary
12. Assumptions & Limitations
13. Future Improvements
14. Author

---

## Project Overview

This project is a prototype pricing model for natural gas storage contracts, built as part of the JPMorgan Chase Quantitative Research Virtual Experience Program (Task 2). The model is designed to calculate the fair value of a contract where a client purchases natural gas during low-price periods, stores it in a facility, and sells it during high-price periods to profit from seasonal price fluctuations.

The model is built in Python and uses historical natural gas price data to look up prices on specific injection and withdrawal dates. It accounts for all relevant cash flows including the cost of buying gas, revenue from selling gas, monthly storage fees, and per-MMBtu injection/withdrawal costs.

This type of model is used by trading desks at financial institutions to quote fair prices to clients before entering into storage contracts. The value produced by the model represents a fair estimate at which both the trading desk and the client would be willing to enter into the agreement.

---

## Background & Motivation

Natural gas is one of the most actively traded energy commodities in the world. Its price is highly seasonal — demand spikes in winter due to heating needs, driving prices up, while summer months see lower demand and lower prices.

This creates a classic arbitrage opportunity for traders:

- Buy gas cheaply in summer
- Pay to store it in a storage facility
- Sell it at a premium in winter
- Profit = selling price - buying price - all associated costs

The challenge is accurately pricing this contract upfront. The trading desk needs to know: given a set of injection dates, withdrawal dates, and cost parameters, what is the fair value of this agreement?

That is exactly what this model solves.

A real-world example from the task brief:
- Buy 1,000,000 MMBtu at $2/MMBtu in summer → cost = $2,000,000
- Sell 1,000,000 MMBtu at $3/MMBtu in winter → revenue = $3,000,000
- Storage cost: $100,000/month x 4 months = $400,000
- Injection/withdrawal cost: $10,000 x 2 = $20,000
- Transport cost: $50,000 x 2 = $100,000
- Net contract value = $3,000,000 - $2,000,000 - $400,000 - $20,000 - $100,000 = $480,000

---

## How Natural Gas Storage Trading Works

### Step 1 — Injection
The client purchases natural gas on the open market on a set of agreed injection dates. The gas is physically pumped into a storage facility (usually underground caverns or tanks). The rate at which gas can be injected is limited by the injection/withdrawal rate parameter.

### Step 2 — Storage
While the gas sits in the facility, the client pays a fixed monthly storage fee to the facility operator. The facility has a maximum capacity (max volume), so the total gas stored at any time cannot exceed this limit.

### Step 3 — Withdrawal
On the agreed withdrawal dates, the client removes the gas from storage and sells it on the market at the prevailing price. Again, the rate of withdrawal is limited by the injection/withdrawal rate.

### Step 4 — Settlement
The net value of the contract is calculated as:

  Total Revenue (from sales)
- Total Cost (from purchases)
- Total Storage Fees (monthly fee x months in storage)
- Total Movement Costs (per MMBtu cost x volume moved x number of dates)
= Contract Value

If this number is positive, the contract is profitable for the client. If negative, the costs outweigh the price difference and the contract loses money.

---

---

## Data

The file Nat_Gas.csv contains historical monthly natural gas prices spanning from October 2020 onwards. Each row contains:

- Dates — end-of-month date (e.g. 10/31/20)
- Prices — price in dollars per MMBtu (e.g. 10.01)

Important: injection and withdrawal dates passed into the function must match dates present in the CSV (end-of-month dates only).

---

## The Pricing Function

```python
def price_contract(injection_dates, withdrawal_dates,
                   injection_withdrawal_rate, max_volume,
                   storage_cost_per_month, injection_withdrawal_cost_per_mmbtu,
                   price_data):
```

### Parameters

| Parameter | Type | Unit | Description |
|-----------|------|------|-------------|
| injection_dates | list of str | dates | Dates when gas is purchased and pumped into storage |
| withdrawal_dates | list of str | dates | Dates when gas is removed from storage and sold |
| injection_withdrawal_rate | float | MMBtu | Volume of gas moved on each injection or withdrawal date |
| max_volume | float | MMBtu | Maximum volume the storage facility can hold |
| storage_cost_per_month | float | USD | Fixed monthly fee paid to the storage facility operator |
| injection_withdrawal_cost_per_mmbtu | float | USD/MMBtu | Per-unit cost for physically moving gas in or out |
| price_data | dict | — | Dictionary mapping datetime objects to gas prices (USD/MMBtu) |

### Returns

| Return Value | Type | Description |
|-------------|------|-------------|
| value | float | Net contract value in USD. Positive = profitable, Negative = loss |

---

## Cash Flow Breakdown

The function calculates the contract value by summing four distinct cash flows:

### 1. Cost of Buying Gas (subtracted)
On each injection date, gas is purchased at the market price and pumped into storage.

```python
for injection_date in injection_dates:
    value -= price_data[injection_date] * injection_withdrawal_rate
```

Example:
- Injection date: June 30, 2021 — price = $10.00/MMBtu
- Rate = 1,000,000 MMBtu
- Cost = $10.00 x 1,000,000 = $10,000,000

### 2. Revenue from Selling Gas (added)
On each withdrawal date, gas is removed from storage and sold at the market price.

```python
for withdrawal_date in withdrawal_dates:
    value += price_data[withdrawal_date] * injection_withdrawal_rate
```

Example:
- Withdrawal date: December 31, 2021 — price = $11.40/MMBtu
- Rate = 1,000,000 MMBtu
- Revenue = $11.40 x 1,000,000 = $11,400,000

### 3. Monthly Storage Cost (subtracted)
The storage facility charges a fixed monthly fee for the entire period the gas is held in storage. The number of months is calculated as the difference in days between the earliest injection date and the latest withdrawal date, divided by 30.

```python
earliest_injection = min(injection_dates)
latest_withdrawal = max(withdrawal_dates)
storage_months = (latest_withdrawal - earliest_injection).days / 30
value -= storage_cost_per_month * storage_months
```

Example:
- Earliest injection: June 30, 2021
- Latest withdrawal: January 31, 2022
- Days in storage: 215 days
- Storage months: 215 / 30 = 7.17 months
- Storage cost: $100,000 x 7.17 = $716,667

### 4. Injection/Withdrawal Cost (subtracted)
Every time gas is physically moved - either injected or withdrawn - a per-MMBtu fee is charged. This covers the operational cost of running the pumping equipment.

```python
value -= injection_withdrawal_cost_per_mmbtu * injection_withdrawal_rate * (len(injection_dates) + len(withdrawal_dates))
```

Example:
- Cost per MMBtu: $0.0025
- Rate: 1,000,000 MMBtu
- Number of moves: 2 injections + 2 withdrawals = 4
- Total cost: $0.0025 x 1,000,000 x 4 = $10,000

---

## Test Cases & Results

### Scenario A — Summer Injection, Winter Withdrawal

This scenario represents the classic seasonal trade: buy cheap in summer, sell expensive in winter.

```python
result1 = price_contract(
    injection_dates=['2021-06-30', '2021-07-31'],
    withdrawal_dates=['2021-12-31', '2022-01-31'],
    injection_withdrawal_rate=1000000,
    max_volume=5000000,
    storage_cost_per_month=100000,
    injection_withdrawal_cost_per_mmbtu=0.0025,
    price_data=price_data
)
```

| Parameter | Value |
|-----------|-------|
| Injection dates | June 30, July 31 2021 |
| Withdrawal dates | December 31 2021, January 31 2022 |
| Rate | 1,000,000 MMBtu per date |
| Storage fee | $100,000/month |
| Movement cost | $0.0025/MMBtu |

Contract Value A: $2,073,333.33


The other example is in the code itself..