import pandas as pd

df = pd.read_parquet("hf://datasets/Skywork/Skywork-Reward-Preference-80K-v0.2/data/train-00000-of-00001.parquet")

print(f"Shape: {df.shape}\n")
print(f"Columns: {df.columns.tolist()}")
print("First 5 rows: \n")
print(df.head())

df_subset = df.sample(n=100, random_state=42).copy()
# df_subset.to_csv("skywork_sample_100.csv", index=False)
df_subset.to_json('skywork_sample.json', orient='records',indent=4)
