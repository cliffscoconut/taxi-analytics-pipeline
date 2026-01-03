import pandas as pd

def generate_parquet():
    df = pd.DataFrame({'hello': [1, 2, 3]})
    df.to_parquet('/tmp/data.parquet')
    print("Parquet file written.")