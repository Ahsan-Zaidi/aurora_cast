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


def block_kp(records, block_start):
    """Return NOAA's Kp for the block that just ended and the block before it.

    Uses one value per 3-hour block (NOAA's Kp forecast feed), matching the
    one-value-per-block GFZ Kp the model trained on. Looks up by block start
    time; a missing block comes back as NaN instead of an error.
    """
    df = pd.DataFrame(records)
    df['time_tag'] = pd.to_datetime(df['time_tag'])
    kp_by_block = df.set_index('time_tag')['kp']
    prev_block = block_start - pd.Timedelta(hours=3)
    kp_values = kp_by_block.reindex([prev_block, block_start])
    return {
        'prev_kp': kp_values[prev_block],
        'kp': kp_values[block_start],
    }



def block_features(block):
    """Turn a blocks 3 hourly rows into the 8 solar wind features, utilizing the same rules as training_blocks_v2"""
    return {
        'min_bz': block['bz_gsm'].min(),
        'max_bt': block['bt'].max(),
        'avg_speed': block['proton_speed'].mean(),
        'avg_density': block['proton_density'].mean(),
        'last_speed': block['proton_speed'].iloc[-1],
        'last_bz': block['bz_gsm'].iloc[-1],
        'last_bt': block['bt'].iloc[-1],
        'last_density': block['proton_density'].iloc[-1],
    }


if __name__ == '__main__':
    import requests
    wind_records = requests.get('https://services.swpc.noaa.gov/json/rtsw/rtsw_wind_1m.json', timeout=10).json()
    mag_records = requests.get('https://services.swpc.noaa.gov/json/rtsw/rtsw_mag_1m.json', timeout=10).json()
    hourly_wind = hourly_means(wind_records, ['proton_speed', 'proton_density'])
    hourly_mag = hourly_means(mag_records, ['bz_gsm', 'bt'])
    hourly = hourly_wind.join(hourly_mag, how='outer')

    block = block_hours(hourly, pd.Timestamp('2026-12-06 15:00'))
    print(block)
    print(block_features(block))

    forecast_records = requests.get('https://services.swpc.noaa.gov/products/noaa-planetary-k-index-forecast.json', timeout=10).json()
    print(block_kp(forecast_records, pd.Timestamp('2026-12-06 15:00')))