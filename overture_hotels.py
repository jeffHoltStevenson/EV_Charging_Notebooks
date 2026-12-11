"""Hotels with websites from Overture Maps places (free, open data: https://overturemaps.org).

OpenStreetMap often has no website for a hotel. Overture's places data (built from Meta, Microsoft
and other sources) usually does, so the hotel map notebooks use it to fill the gaps.

The data is read straight from Overture's public S3 bucket with pyarrow (no account or key).
Scanning a region takes about 5 minutes, so the hotels found are cached in trip_data/ and reused.
"""
import json
from pathlib import Path

CACHE_DIR = Path(__file__).with_name("trip_data")
BUCKET = "overturemaps-us-west-2/release"
LODGING = {"hotel", "lodging", "inn", "resort", "bed_and_breakfast", "private_lodging", "lodge", "cabin"}


def _latest_release(s3):
    from pyarrow import fs
    return sorted(i.path for i in s3.get_file_info(fs.FileSelector(BUCKET)))[-1]


def _scan(bbox):
    import pyarrow.compute as pc
    import pyarrow.dataset as ds
    from pyarrow import fs

    s3 = fs.S3FileSystem(anonymous=True, region="us-west-2")
    release = _latest_release(s3)
    data = ds.dataset(f"{release}/theme=places/type=place/", filesystem=s3, format="parquet")
    x0, y0, x1, y1 = bbox
    inside = ((pc.field("bbox", "xmin") >= x0) & (pc.field("bbox", "xmax") <= x1)
              & (pc.field("bbox", "ymin") >= y0) & (pc.field("bbox", "ymax") <= y1))
    table = data.to_table(filter=inside & pc.field("basic_category").isin(sorted(LODGING)),
                          columns=["names", "brand", "websites", "bbox"])
    hotels = []
    for r in table.to_pylist():
        web = [w for w in r["websites"] or [] if w]
        if web:
            hotels.append({"name": r["names"]["primary"], "brand": ((r["brand"] or {}).get("names") or {}).get("primary"),
                           "website": web[0], "lat": round(r["bbox"]["ymin"], 6), "lon": round(r["bbox"]["xmin"], 6)})
    return {"release": release.rsplit("/", 1)[-1], "bbox": list(bbox), "hotels": hotels}


def hotels(bbox, refresh=False):
    """Lodging places with a website inside bbox = (west, south, east, north), as dicts with
    name, brand, website, lat and lon. Uses a cached scan that covers bbox when there is one."""
    bbox = [round(v, 1) for v in bbox]
    for path in sorted(CACHE_DIR.glob("overture_hotels_*.json")):
        cached = json.loads(path.read_text())
        cx0, cy0, cx1, cy1 = cached["bbox"]
        if not refresh and cx0 <= bbox[0] and cy0 <= bbox[1] and cx1 >= bbox[2] and cy1 >= bbox[3]:
            return cached["hotels"]
    data = _scan(bbox)
    name = "_".join(f"{v:g}" for v in bbox).replace("-", "m")
    (CACHE_DIR / f"overture_hotels_{name}.json").write_text(json.dumps(data))
    return data["hotels"]
