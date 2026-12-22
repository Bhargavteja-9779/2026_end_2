"""python scripts/ossl_to_parquet.py ossl_all_L0_v1.2.csv.gz ossl.parquet"""
import csv, gzip, sys
import pyarrow as pa, pyarrow.csv as c, pyarrow.parquet as q
src, dst = sys.argv[1:3]
with gzip.open(src, "rt") as f: cols = next(csv.reader(f))
ty = {x: pa.float32() if x.startswith("scan_") else pa.string() for x in cols}
r = c.open_csv(src, read_options=c.ReadOptions(block_size=64 << 20), convert_options=c.ConvertOptions(column_types=ty, null_values=["", "NA", "NaN"], strings_can_be_null=True))
with q.ParquetWriter(dst, r.schema, compression="zstd") as w:
    for b in r: w.write_batch(b)
