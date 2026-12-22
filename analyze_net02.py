import pandas as pd
import numpy as np

df = pd.read_csv("net02_combined.csv")

print(df.head())
print(df.shape)
df.info()

print("\nMissing values:")
print(df.isnull().sum())

print("\nDuplicate trials:")
print(df.duplicated(subset=["file", "threads", "trial"]).sum())

print("\nTrials per configuration:")
print(df.groupby(["file", "threads"]).size())

print("\nUnique hashes per configuration:")
print(df.groupby(["file", "threads"])["hash"].nunique())

print("\nInvalid execution times:")
print((df["time_seconds"] <= 0).sum())

summary = df.groupby(["file", "size_bytes", "threads"])["time_seconds"].agg(
    mean_time="mean",
    median_time="median",
    std_time="std",
    min_time="min",
    max_time="max",
    trials="count"
).reset_index()

print("\nDescriptive statistics:")
print(summary.to_string(index=False))

baseline = summary[summary["threads"] == 1][
    ["file", "mean_time"]
].rename(columns={"mean_time": "baseline_time"})

summary = summary.merge(baseline, on="file")

summary["speedup"] = (
    summary["baseline_time"] / summary["mean_time"]
)

summary["efficiency_percent"] = (
    summary["speedup"] / summary["threads"]
) * 100

summary["size_gib"] = summary["size_bytes"] / (1024 ** 3)

summary["throughput_gib_s"] = (
    summary["size_gib"] / summary["mean_time"]
)

summary["cv_percent"] = (
    summary["std_time"] / summary["mean_time"]
) * 100

print("\nPerformance metrics:")

print(summary[[
    "file",
    "threads",
    "mean_time",
    "speedup",
    "efficiency_percent",
    "throughput_gib_s",
    "cv_percent"
]].to_string(index=False))

summary.to_csv("net02_summary.csv", index=False)

primary = pd.read_csv("combined_results.csv")

comparison = primary.merge(
    df,
    on=["file", "size_bytes", "threads", "trial"],
    suffixes=("_primary", "_net02"),
    validate="one_to_one"
)

mismatches = comparison[
    comparison["hash_primary"] != comparison["hash_net02"]
]

print("\nCross-server validation:")
print("Matched trials:", len(comparison))
print("Hash mismatches:", len(mismatches))

assert len(df) == 175
assert not df.isnull().any().any()
assert not df.duplicated(
    subset=["file", "threads", "trial"]
).any()
assert (df["time_seconds"] > 0).all()
assert (df.groupby(["file", "threads"]).size() == 5).all()
assert (df.groupby(["file", "threads"])["hash"].nunique() == 1).all()
assert len(comparison) == 125
assert mismatches.empty

print("All validation checks passed.")
