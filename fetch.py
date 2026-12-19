import json
import time
import requests
from datetime import datetime

def fetch_luogu():
    url = "https://www.luogu.com.cn/contest/list?_contentOnly=1"
    headers = {
        "x-lentille-request": "content-only",
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
        "Referer": "https://www.luogu.com.cn/contest/list",
        "Accept": "application/json, text/plain, */*",
    }
    try:
        r = requests.get(url, headers=headers, timeout=10)
        if r.status_code != 200:
            print("luogu status error:", r.status_code, r.text[:200])
            return []
        data = r.json()
        result = data.get("data", {}).get("contests", {}).get("result", [])
        now = time.time()
        out = []
        for c in result:
            end = c.get("endTime", 0)
            if end and end < now:
                continue
            name = c.get("name", "")
            if "入门" in name:
                ctype = "luogu-入门"
            elif "基础" in name:
                ctype = "luogu-基础"
            elif "月赛" in name:
                ctype = "luogu-月赛"
            else:
                ctype = "luogu-其他"
            out.append({
                "platform": "luogu",
                "id": c.get("id"),
                "name": name,
                "start": c.get("startTime"),
                "end": end,
                "type": ctype,
                "link": f"https://www.luogu.com.cn/contest/{c.get('id')}"
            })
        return out
    except Exception as e:
        print("luogu error", e)
        return []

def fetch_cf():
    url = "https://codeforces.com/api/contest.list"
    try:
        r = requests.get(url, timeout=10)
        data = r.json().get("result", [])
        out = []
        for c in data:
            if c.get("phase") == "FINISHED":
                continue
            name = c.get("name", "")
            if "Div. 1" in name and "Div. 2" not in name:
                ctype = "cf-div1"
            elif "Div. 2" in name:
                ctype = "cf-div2"
            elif "Educational" in name:
                ctype = "cf-edu"
            else:
                ctype = "cf-other"
            start = c.get("startTimeSeconds")
            dur = c.get("durationSeconds", 0)
            out.append({
                "platform": "cf",
                "id": c.get("id"),
                "name": name,
                "start": start,
                "end": start + dur,
                "type": ctype,
                "link": f"https://codeforces.com/contest/{c.get('id')}"
            })
        return out
    except Exception as e:
        print("cf error", e)
        return []

def fetch_atcoder():
    # 先预留，如果以后加 AtCoder 再补这里
    return []

if __name__ == "__main__":
    contests = fetch_luogu() + fetch_cf() + fetch_atcoder()
    contests.sort(key=lambda x: x["start"])
    with open("contests.json", "w", encoding="utf-8") as f:
        json.dump(contests, f, ensure_ascii=False, indent=2)
    print(f"fetched {len(contests)} contests")