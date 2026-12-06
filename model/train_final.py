"""Train the final Model v2 on ALL years and save it for live predictions.

Same recipe as the evaluated model (v2 features, random_state=42), but trained
on 1995 to mid-October 2026, train + valid + test. The test set's job is done,
and 2020-2026 is the current solar cycle, the data most like what the model
will see live.

Note: the reported test score came from the version trained on 1995-2019.
This model has no held-out score of its own; live scoring is its real test.

Output: models/aurora_cast_v2.joblib
Usage: python model/train_final.py
"""
import joblib
import pandas as pd
from pathlib import Path
from split import load_splits
from train import FEATURES, TARGET
from sklearn.ensemble import HistGradientBoostingRegressor


def main():
    train, valid, test = load_splits('data/training_blocks_v2.csv')
    final_df = pd.concat([train, valid, test])
    print(f'Total rows in final_df: {len(final_df)}')

    x_train = final_df[FEATURES]
    y_train = final_df[TARGET]

    model = HistGradientBoostingRegressor(random_state=42)
    model.fit(x_train, y_train)

    Path('models').mkdir(exist_ok=True)

    joblib.dump(model, 'models/aurora_cast_v2.joblib')
    loaded = joblib.load('models/aurora_cast_v2.joblib')
    print(loaded.predict(final_df[FEATURES].head()))


if __name__ == '__main__':
    main()
