import json
import re
from datetime import datetime, timezone
from pathlib import Path
from urllib.request import Request, urlopen

url = "https://api.weather.gov/alerts/active?area=CA"
counties = {
    "006001", "006013", "006041", "006055", "006075",
    "006081", "006085", "006087", "006095", "006097",
}
water_events = re.compile(r"flood|hydrologic|coastal|surf|tsunami|surge|rain", re.I)

request = Request(url, headers={
    "User-Agent": "LiaofanLin-NOAA/git-action-test",
    "Accept": "application/geo+json",
})

with urlopen(request, timeout=60) as response:
    data = json.load(response)

data["features"] = [
    feature for feature in data["features"]
    if counties.intersection(feature["properties"].get("geocode", {}).get("SAME", []))
    and water_events.search(feature["properties"]["event"])
]

now = datetime.now(timezone.utc)
path = Path("data") / f"alerts-{now:%Y%m%dT%H%M%SZ}.geojson"
path.parent.mkdir(parents=True, exist_ok=True)
path.write_text(json.dumps(data, indent=2) + "\n")
print(f"Saved {len(data['features'])} alerts to {path}")
