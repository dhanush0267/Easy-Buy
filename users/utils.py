import json 
import urllib.parse
import urllib.request


def get_json(url):
    request = urllib.request.Request(url, headers={"User-Agent": "MyStore/1.0"})
    with urllib.request.urlopen(request, timeout=6) as response:
        return json.load(response)


def fetch_product_image(name, category=""):
    # Each source: (url, search parameters, key holding the results, image keys)
    sources = [
        ("https://world.openfoodfacts.org/cgi/search.pl?",
         {"search_terms": name, "search_simple": 1, "action": "process",
          "json": 1, "page_size": 5, "fields": "image_front_url"},
         "products", ["image_front_url"]),
        ("https://api.openverse.org/v1/images/?",
         {"q": f"{name} {category}".strip(), "page_size": 10},
         "results", ["thumbnail", "url"]),
    ]

    for url, params, results_key, image_keys in sources:
        try:
            data = get_json(url + urllib.parse.urlencode(params))
            for item in data.get(results_key, []):
                for key in image_keys:
                    if item.get(key):
                        return item[key]
        except Exception:
            continue   # this source failed, try the next one

    return ""