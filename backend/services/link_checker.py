from concurrent.futures import ThreadPoolExecutor, as_completed
import requests
from services.security import validate_target

HEADERS = {"User-Agent": "TestPilotAI/1.0 (+authorized website QA)"}


def check_one(link):
    url = link.get("url", "")
    if not url.startswith(("http://", "https://")):
        return {"url": url, "text": link.get("text", ""), "status": "SKIPPED", "status_code": None,
                "passed": None, "details": "Non-HTTP link"}
    try:
        validate_target(url)
        response = requests.get(url, headers=HEADERS, timeout=8, allow_redirects=True, stream=True)
        code = response.status_code
        response.close()
        status = "PASS" if code < 400 else "FAIL"
        return {"url": url, "text": link.get("text", ""), "status": status,
                "status_code": code, "passed": code < 400, "details": response.url}
    except ValueError as exc:
        return {"url": url, "text": link.get("text", ""), "status": "SKIPPED",
                "status_code": None, "passed": None, "details": str(exc)}
    except requests.RequestException as exc:
        return {"url": url, "text": link.get("text", ""), "status": "ERROR",
                "status_code": None, "passed": False, "details": str(exc)[:250]}


def check_links(links):
    unique, seen = [], set()
    for link in links:
        target = link.get("url")
        if target and target not in seen:
            seen.add(target)
            unique.append(link)
    results = [None] * len(unique)
    with ThreadPoolExecutor(max_workers=8) as pool:
        futures = {pool.submit(check_one, link): i for i, link in enumerate(unique)}
        for future in as_completed(futures):
            results[futures[future]] = future.result()
    return results
