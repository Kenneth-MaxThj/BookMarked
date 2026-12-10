from datasets import load_dataset
import pandas as pd

ds = load_dataset("cardiffnlp/x_sensitive")
df = ds['train'].to_pandas()

df.to_csv("train.csv", index=False)

df = ds['validation'].to_pandas()

df.to_csv("validation.csv", index=False)

df = ds['test'].to_pandas()

df.to_csv("test.csv", index=False)
