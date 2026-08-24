import requests
import json
import re

class ExpressionNotFoundError(Exception):
    pass

def eradicateHTML(s: str):
    r = r"<[^>]*>" # Regular expression to cut off all HTML elements
    return re.sub(r, '', s)

def relationSearch(query: str) -> dict:
    response: requests.Response = requests.get(f"https://korean.dict.naver.com/api3/koen/relationSearch?query={query}", headers={"User-Agent": "curl/8.9.1"})
    return response.json()

def getServerDate() -> dict:
    return requests.get("https://korean.dict.naver.com/api/koen/getServerDate").json()

def search(query: str, shouldSearchVlive: bool = True, lang: str = "en") -> dict:
    # The following dicts are the result of a translation from curl to Python requests on https://curlconverter.com/
    headers = {
        'accept': 'application/json, text/javascript, */*; q=0.01',
        'accept-language': 'it-IT,it;q=0.9,en-US;q=0.8,en;q=0.7,ko;q=0.6',
        'alldict-locale': 'en',
        'baggage': 'sentry-environment=production,sentry-release=5.1.21-20260821182802,sentry-trace_id=96a1a0aa35094a46a2ca96af21e2b0f1',
        'priority': 'u=1, i',
        'referer': 'https://korean.dict.naver.com/koendict/',
        'sec-ch-ua': '"Not=A?Brand";v="99", "Google Chrome";v="151", "Chromium";v="151"',
        'sec-ch-ua-mobile': '?0',
        'sec-ch-ua-platform': '"Windows"',
        'sec-fetch-dest': 'empty',
        'sec-fetch-mode': 'cors',
        'sec-fetch-site': 'same-origin',
        'sentry-trace': '96a1a0aa35094a46a2ca96af21e2b0f1-81e3802662a4b433',
        'user-agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/151.0.0.0 Safari/537.36',
        'x-requested-with': 'XMLHttpRequest'
    }

    params = {
        'query': query,
        'm': 'mobile',
        'shouldSearchVlive': ('true' if shouldSearchVlive else 'false'),
        'lang': lang,
    }

    response: requests.Response = requests.get('https://korean.dict.naver.com/api3/koen/search', params=params, cookies={}, headers=headers)
    return response.json()

def getMeanings(query: str, shouldSearchVlive: bool = True, lang: str = "en") -> list[list[str]]:
    """Direct way to query for a meaning, extracting the meaning from search()"""
    result: dict = search(query, shouldSearchVlive, lang)
    return [[eradicateHTML(x["value"]) for x in y["means"]] for y in result["searchResultMap"]["searchResultListMap"]["WORD"]["items"][0]["meansCollector"]]

def getDetailedMeanings(query: str, shouldSearchVlive: bool = True, lang: str = "en") -> list[tuple[list[tuple[str, str]], str, str]]:
    """Returns meanings in a structured format: list[tuple[list[tuple[meaning: str, example: str (might be the empty string)]], part of speech: str, part of speech (translated): str]]"""
    result: dict = search(query, shouldSearchVlive, lang)
    if len(result["searchResultMap"]["searchResultListMap"]["WORD"]["items"]) == 0:
        raise ExpressionNotFoundError("Expression not found")
    return [([(eradicateHTML(x["value"]), eradicateHTML(x["exampleOri"] + ("\n" + x["exampleTrans"] if x["exampleTrans"] is not None and len(x["exampleTrans"]) > 0 else "") if x["exampleOri"] is not None else "")) for x in y["means"]], y["partOfSpeech"], y["partOfSpeech2"]) for y in result["searchResultMap"]["searchResultListMap"]["WORD"]["items"][0]["meansCollector"]]


if __name__ == "__main__":
    query = "대한민국"
    meanings = getDetailedMeanings(query)
    print(f"==== Meanings for {query} ====\n\n")
    for m in meanings:
        print(m[1] + " (" + m[2] + ")\n\n" + "\n".join([x[0] + ("" if len(x[1]) == 0 else " (example: " + x[1] + ")") for x in m[0]]))