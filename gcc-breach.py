#!/usr/bin/env python3
"""GoldCoast Cyber - gcc-breach
Check emails against known data breaches (HaveIBeenPwned API).
Usage: python3 gcc-breach.py company.com email1@company.com [email2 ...]
"""
import sys, json, os, time, datetime, requests

REPORT_DIR = "reports"
HIBP_URL = "https://haveibeenpwned.com/api/v3/breachedaccount/{}"
HEADERS = {"User-Agent": "GoldCoastCyber-BreachCheck/1.0 (authorized business check)"}

def check_email(email, api_key=None):
    url = HIBP_URL.format(email)
    headers = dict(HEADERS)
    if api_key:
        headers["hibp-api-key"] = api_key
    try:
        r = requests.get(url, headers=headers, timeout=20)
        if r.status_code == 404:
            return {"email": email, "breached": False, "breaches": []}
        if r.status_code == 200:
            data = r.json()
            breaches = [{
                "name": b.get("Name"),
                "title": b.get("Title"),
                "date": b.get("BreachDate"),
                "pwn_count": b.get("PwnCount"),
                "data_classes": b.get("DataClasses", []),
            } for b in data]
            return {"email": email, "breached": True, "breaches": breaches}
        return {"email": email, "breached": None, "error": f"HTTP {r.status_code}"}
    except Exception as e:
        return {"email": email, "breached": None, "error": str(e)}

def main():
    if len(sys.argv) < 3:
        print("Usage: python3 gcc-breach.py company.com email1@company.com [email2 ...]")
        sys.exit(1)
    company = sys.argv[1]
    emails = sys.argv[2:]
    api_key = os.environ.get("HIBP_API_KEY")
    print(f"[*] GoldCoast Cyber Breach Check - {company}")
    results = {
        "company": company,
        "date": datetime.datetime.now(datetime.UTC).strftime("%Y-%m-%d %H:%M UTC"),
        "emails": []
    }
    for i, email in enumerate(emails):
        print(f"[*] Checking {email} ...")
        results["emails"].append(check_email(email, api_key))
        if i < len(emails) - 1:
            time.sleep(1.6)
    results["summary"] = {
        "total_checked": len(emails),
        "breached_count": sum(1 for e in results["emails"] if e.get("breached") is True),
        "clean_count": sum(1 for e in results["emails"] if e.get("breached") is False)
    }
    os.makedirs(REPORT_DIR, exist_ok=True)
    base = f"{REPORT_DIR}/{company}-breach-{datetime.datetime.now(datetime.UTC).strftime('%Y%m%d')}"
    with open(base + ".json", "w") as f:
        json.dump(results, f, indent=2)
    print(json.dumps(results, indent=2))
    print(f"[+] Saved JSON: {base}.json")

if _name_ == "_main_":
    main()
