"""
Author: Ahmad A Mourad Jr
"""

import pandas as pd
import numpy as np
import warnings
from pandas.tseries.offsets import BMonthEnd

# --------------------
# get first notice date for each month;
def calculate_last_business_day(row):
    year = row['year']
    month = row['month']
    if month == 1:
        year -= 1
        month = 12
    else:
        month -= 1
    
    first_day_of_month = pd.Timestamp(year = year, month = month, day = 1)
    last_business_day = first_day_of_month + BMonthEnd(0)
    
    return last_business_day
# --------------------

# --------------------
# get relavant information for each contract;
def get_contract_info(df: pd.DataFrame, 
                      date: pd.Timestamp, 
                      future_index: int) -> dict:
    """
    extracts relevant information about futures contracts based on a given date and contract index.

    Parameters:
    - df: dataFrame containing information about futures contracts;
    - date: reference date (datetime or Timestamp) to filter contracts (only contracts with a 'first_notice' date after this will be considered);
    - future_index: index of the desired futures contract (1-based index). 

    Returns:
    - info: a dictionary containing information about the relevant futures contracts:
        - 'first_future': the first available contract after the given date.
        - 'current_future': the contract corresponding to the provided future_index.
        - 'next_future': the contract immediately following the current_future (only included if future_index is less than the total number of available contracts)      
    """

    # initialize an empty dictionary to store contract information
    info = {}

     # filter the DataFrame to include only contracts with a 'first_notice' date after the given date
    df_ = df[df['first_notice'] > date].copy()

    # if no contracts are available or the future_index exceeds the number of available contracts
    if df_.empty or future_index > len(df_):
        pass # Do nothing, return an empty dictionary

    # if the future_index corresponds to the last available contract
    elif future_index == len(df_):
        df_['days_difference'] = df_['first_notice'] - date # calculate the difference in days between 'first_notice' and the given date
        df_ = df_.sort_values(by='days_difference')  # sort contracts by the days difference (ascending order)
        info['first_future'] = df_.iloc[0].copy()  # store information about the first available contract
        info['current_future'] = df_.iloc[future_index - 1].copy() # store information about the current contract (last one in this case)
    
    # if the future_index is less than the total number of available contracts
    elif future_index < len(df_):
        df_['days_difference'] = df_['first_notice'] - date # calculate the difference in days between 'first_notice' and the given date
        df_ = df_.sort_values(by='days_difference') # sort contracts by the days difference (ascending order)
        info['first_future'] = df_.iloc[0].copy() # store information about the first available contract
        info['current_future'] = df_.iloc[future_index - 1].copy()  # store information about the current contract
        info['next_future'] = df_.iloc[future_index].copy()  # store information about the next contract
    
    return info
# --------------------

# --------------------
# set synthetic price given parameters;
def set_synthetic_price(date: pd.Timestamp, 
                        prices: pd.DataFrame,
                        current_ticker: str, 
                        first_notice: pd.Timestamp, 
                        next_ticker: str = None, 
                        days_before_roll: int = 5) -> float:
    """
    Calculates the synthetic price of an asset based on parameters such as date, futures contract prices, and roll period;

    Parameters:
    - date: reference date for calculating the synthetic price;
    - prices: dataFrame or series containing the prices of futures contracts. 
    - current_ticker: identifier of the current contract (e.g., symbol or code of the futures contract).
    - first_notice: first notice date of the current contract.
    - next_ticker: identifier of the next futures contract. 
    - days_before_roll: number of days before the first notice date to start the roll period.

    Returns:
    - synthetic_prices: synthetic price calculated based on the provided parameters.      
    """

    # if the date is before the start of the roll period
    if date <= first_notice - pd.Timedelta(days = days_before_roll):
        synthetic_prices = prices.loc[current_ticker]  #the synthetic price is equal to the price of the current contract

    # if the date is within the roll period
    elif first_notice - pd.Timedelta(days = days_before_roll) < date <= first_notice:
        if next_ticker:  # check if there is a next contract available
            days_to_first_notice = (first_notice - date).days # calculate the number of days remaining until the first notice date
            weight_current = days_to_first_notice / days_before_roll  # calculate weights for the current and next contracts
            weight_next = 1 - weight_current
            synthetic_prices = weight_current * prices.loc[current_ticker] + weight_next * prices.loc[next_ticker]  # calculate the synthetic price as a weighted average of the two contracts' prices
        else:
            synthetic_prices = prices.loc[current_ticker] # if no next contract is available, use only the price of the current contract

    return synthetic_prices # return the calculated synthetic price
# --------------------
