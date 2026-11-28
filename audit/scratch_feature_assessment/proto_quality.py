import time
import numpy as np, pandas as pd
from pathlib import Path
from sklearn.model_selection import train_test_split
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.impute import SimpleImputer
from sklearn.pipeline import make_pipeline

D = Path('Final Assignment/telecom')
df = pd.read_csv(D / 'Record.csv').merge(pd.read_csv(D / 'Client.csv'), on='Customer_ID', validate='one_to_one')
SEED = 42
FEATURES = ["months", "eqpdays", "phones", "models", "rev_Mean", "mou_Mean", "totmrc_Mean", "ovrmou_Mean", "ovrrev_Mean", "roam_Mean",
            "change_mou", "change_rev", "drop_blk_Mean", "attempt_Mean", "custcare_Mean", "avg3mou", "avg6mou", "avg3rev", "avg6rev"]
df.loc[df.eqpdays.lt(0), 'eqpdays'] = np.nan
train, hold = train_test_split(df, test_size=0.4, stratify=df.churn, random_state=SEED)
val, test = train_test_split(hold, test_size=0.5, stratify=hold.churn, random_state=SEED)
print(len(train), len(val))

for c in ['hnd_price', 'uniqsubs', 'actvsubs', 'totrev']:
    s = train[c]
    print(c, 'missing%', round(s.isna().mean() * 100, 2), 'zeros%', round((s == 0).mean() * 100, 2), 'neg', int((s < 0).sum()),
          'nunique', s.nunique(), 'q', s.quantile([.01, .5, .99]).round(2).tolist(), 'max', s.max())
for c in ['hnd_webcap', 'dualband', 'refurb_new', 'asl_flag']:
    print(c, train[c].value_counts(dropna=False).to_dict())

t = time.time()
m = make_pipeline(SimpleImputer(strategy='median', add_indicator=True),
                  HistGradientBoostingClassifier(max_iter=200, max_leaf_nodes=15, l2_regularization=1.0, random_state=SEED))
m.fit(train[FEATURES], train.churn)
h = m[-1]
print('fit sec', round(time.time() - t, 2), 'n_iter_', h.n_iter_, 'early_stopping param', h.early_stopping, 'validation fraction', h.validation_fraction,
      '_use_validation_data', getattr(h, '_use_validation_data', None))
for s in (43, 44):
    m2 = make_pipeline(SimpleImputer(strategy='median', add_indicator=True),
                       HistGradientBoostingClassifier(max_iter=200, max_leaf_nodes=15, l2_regularization=1.0, random_state=s))
    m2.fit(train[FEATURES], train.churn)
    print(s, m2[-1].n_iter_)
