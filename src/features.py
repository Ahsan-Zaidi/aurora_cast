import pandas as pd


def hourly_means(records, fields):
    """Turn NOAA 1-minute records into hourly averages (active spacecraft only)."""
    df = pd.DataFrame(records)
    df = df[df['active']]
    df['time_tag'] = pd.to_datetime(df['time_tag'])

    df['hour'] = df['time_tag'].dt.floor('h')
    hourly = df.groupby('hour')[fields].mean()
    return hourly


def last_block_start(now):
    """Return the start of the most recent fully finished 3 hour block (UTC)"""
    current_block = now.floor('3h')
    last_block = current_block - pd.Timedelta(hours=3)
    return last_block


def block_hours(hourly, block_start):
    """Return the block's 3 hourly rows, in order.

    Selects by label (block_start, +1h, +2h), so a partial current hour
    is never included. Hours with no data come back as NaN, the same
    way missing OMNI hours were NULL in training.
    """
    hour_blocks = [block_start + pd.Timedelta(hours=i) for i in range(3)]
    return hourly.reindex(hour_blocks)


if __name__ == '__main__':
    import requests
    records = requests.get('https://services.swpc.noaa.gov/json/rtsw/rtsw_wind_1m.json', timeout=10).json()
    hourly = hourly_means(records, ['proton_speed', 'proton_density'])
    print(hourly.tail())
    print(f'{len(records)} records → {len(hourly)} hours')

    print(last_block_start(pd.Timestamp('2026-12-06 21:05')))
    print(last_block_start(pd.Timestamp('2026-12-06 21:00:00')))

    print(block_hours(hourly, pd.Timestamp('2026-12-06 15:00')))
    print(block_hours(hourly, pd.Timestamp('2026-12-01 00:00')))