import pandas as pd
import numpy as np
import altair as alt
from factor_analyzer.factor_analyzer import FactorAnalyzer
import random
alt.data_transformers.disable_max_rows()

rng = np.random.default_rng()
gcb_particpant_df = pd.read_csv("https://data-visualization-benchmark.s3.us-west-2.amazonaws.com/gcb/gcb_by_participant_df.csv").reset_index()
analysis_df = gcb_particpant_df[["X_id", "gameID", "accuracy", "gcbID",
                                 "origStudy", "origStudy_taskCategorization",
                                 "graphType", "math_sum", "recruitmentPlatform"]
                                ].dropna()
gcb_particpant_df["gcbItem"] = gcb_particpant_df["gcbID"]

def factor_analysis_loadings(df, n_factors):
  """Factor analysis """
  fa = FactorAnalyzer(n_factors=n_factors, rotation='promax', method='minres')
  fa.fit(df)
  return fa.loadings_, fa