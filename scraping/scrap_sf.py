import json
import requests
from bs4 import BeautifulSoup


base_url = "https://strasbourgfurieuse.demosphere.net"

r = requests.get(base_url)

soup = BeautifulSoup(r.text, 'html.parser')

events = soup.select('#calendar tr')

out = []

for e in events:

    link = e.select("a")[0]["href"]

    url = base_url + link
    re = requests.get(url)

    eventmain = BeautifulSoup(re.text, "html.parser").select("#eventMain")[0]
    date = eventmain.select(".date")[0]["data-val"]
    time = eventmain.select(".time")[0]["data-val"]
    address = eventmain.select(".address-text")[0].text
    title = eventmain.select("#eventTitle")[0].text
    description = eventmain.select("#htmlView .textPart")[0].text
    imgs = eventmain.select("#htmlView img")
    img_url = (base_url + imgs[0]["src"]) if imgs else None
    orig_sources = eventmain.select("#htmlView .demosphere-sources a")
    orig_sources_url = orig_sources[0]["href"] if orig_sources else None

    if description.startswith(title):
        description = description[len(title):]

    description = description.strip()

    # FIXME : parse the original url too when it's there ?

    out.append({
        "source": url,
        "date": date,
        "time": time,
        "address": address,
        "title": title,
        "description": description,
        "img_url": img_url,
        "orig_source_url": orig_sources_url,
    })

json.dump(out, open("sf.json", "w"), indent=4)
