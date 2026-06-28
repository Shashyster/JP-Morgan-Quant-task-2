import pandas as pd

df = pd.read_csv('Nat_Gas.csv')

df['Dates'] = pd.to_datetime(df['Dates'], format='mixed')
price_data = dict(zip(df['Dates'], df['Prices']))

def price_contract(injection_dates, withdrawal_dates,
                   injection_withdrawal_rate, max_volume,
                   storage_cost_per_month, injection_withdrawal_cost_per_mmbtu,
                   price_data):
    value = 0
    injection_dates = pd.to_datetime(injection_dates)
    withdrawal_dates = pd.to_datetime(withdrawal_dates)
    
    for injection_date in injection_dates:
        value -= price_data[injection_date] * injection_withdrawal_rate
    for withdrawal_date in withdrawal_dates:
        value += price_data[withdrawal_date] * injection_withdrawal_rate
    
    earliest_injection = min(injection_dates)
    latest_withdrawal = max(withdrawal_dates)
    
    storage_months = (latest_withdrawal - earliest_injection).days / 30

    value -= storage_cost_per_month * storage_months
    value -= injection_withdrawal_cost_per_mmbtu * injection_withdrawal_rate * (len(injection_dates) + len(withdrawal_dates))
    
    return value
   

   
result1 = price_contract(
        injection_dates=['2021-06-30', '2021-07-31'],
        withdrawal_dates=['2021-12-31', '2022-01-31'],
        injection_withdrawal_rate=1000000,
        max_volume=5000000,
        storage_cost_per_month=100000,
        injection_withdrawal_cost_per_mmbtu=0.0025,
        price_data=price_data
)

print(f"contract value A: ${result1:,.2f}")

result2 = price_contract(
        injection_dates=['2021-10-31', '2021-11-30'],
        withdrawal_dates=['2022-01-31', '2022-02-28'],
        injection_withdrawal_rate=2000000,
        max_volume=5000000,
        storage_cost_per_month=125000,
        injection_withdrawal_cost_per_mmbtu=0.0023,
        price_data=price_data
)
print(f"contract value B: ${result2:,.2f}")
