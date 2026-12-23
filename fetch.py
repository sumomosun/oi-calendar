import json
import re
import time
import requests
from datetime import datetime, timezone
from urllib.parse import urljoin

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
            print("luogu status error:", r.status_code)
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
    url = "https://atcoder.jp/contests/"
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    }
    try:
        r = requests.get(url, headers=headers, timeout=10)
        if r.status_code != 200:
            print("atcoder status error:", r.status_code)
            return []
        html = r.text
        m = re.search(r'id="contest-table-upcoming".*?</tbody>', html, re.S)
        if not m:
            print("atcoder upcoming table not found")
            return []
        block = m.group(0)

        rows = re.findall(r'<tr>(.*?)</tr>', block, re.S)
        out = []
        now = time.time()
        for row in rows:
            tm = re.search(r'<time[^>]*>(.*?)</time>', row, re.S)
            am = re.search(r'<a[^>]*href="(/contests/[^"]+)"[^>]*>(.*?)</a>', row, re.S)
            tds = re.findall(r'<td[^>]*>(.*?)</td>', row, re.S)
            if not tm or not am:
                continue
            time_str = re.sub(r'<[^>]+>', '', tm.group(1)).strip()
            href = am.group(1)
            name = re.sub(r'<[^>]+>', '', am.group(2)).strip()

            start = None
            for fmt in ("%Y-%m-%d %H:%M:%S%z", "%Y-%m-%d %H:%M%z"):
                try:
                    dt = datetime.strptime(time_str, fmt)
                    start = int(dt.timestamp())
                    break
                except ValueError:
                    continue
            if start is None:
                continue

            duration = 0
            if len(tds) >= 3:
                dur_str = re.sub(r'<[^>]+>', '', tds[2]).strip()
                dm = re.search(r'(\d+):(\d+)', dur_str)
                if dm:
                    duration = int(dm.group(1)) * 3600 + int(dm.group(2)) * 60
            end = start + duration if duration else start + 2 * 3600
            if end < now:
                continue

            if "ABC" in name or "Beginner" in name:
                ctype = "atcoder-abc"
            elif "ARC" in name or "Regular" in name:
                ctype = "atcoder-arc"
            elif "AGC" in name or "Grand" in name:
                ctype = "atcoder-agc"
            elif "AHC" in name or "Heuristic" in name:
                ctype = "atcoder-ahc"
            else:
                ctype = "atcoder-other"

            out.append({
                "platform": "atcoder",
                "id": href.split("/")[-1],
                "name": name,
                "start": start,
                "end": end,
                "type": ctype,
                "link": urljoin(url, href),
            })
        return out
    except Exception as e:
        print("atcoder error", e)
        return []

def fetch_acgo():
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
        "Referer": "https://www.acgo.cn/contest",
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
    }
    out = []
    now = time.time()

    try:
        r1 = requests.get("https://gateway.acgo.cn/acgoMatch/v1/apply/matchStart", headers={
            "User-Agent": headers["User-Agent"],
            "Referer": "https://www.acgo.cn/",
            "Accept": "application/json, text/plain, */*",
        }, timeout=15)
        if r1.status_code == 200:
            js = r1.json()
            for c in (js.get("data") or []):
                start = c.get("startTime")
                end = c.get("endTime")
                if not start or not end or end < now:
                    continue
                name = c.get("title") or c.get("matchName") or ""
                mid = c.get("matchId") or c.get("id")
                out.append(build_acgo_item(mid, name, start, end))
    except Exception as e:
        print("acgo matchStart error", e)

    if out:
        return out

    try:
        r2 = requests.get("https://www.acgo.cn/contest", headers=headers, timeout=15)
        if r2.status_code != 200:
            print("acgo html status error:", r2.status_code)
            return []
        html = r2.text

        m = re.search(r'<script id="__NEXT_DATA__"[^>]*>(.*?)</script>', html, re.S)
        if m:
            try:
                data = json.loads(m.group(1))
                lst = data.get("props", {}).get("pageProps", {}).get("listData", {}).get("list", [])
                for c in lst:
                    start = c.get("startTime")
                    end = c.get("endTime")
                    if not start or not end or end < now:
                        continue
                    name = c.get("title", "")
                    mid = c.get("matchId")
                    out.append(build_acgo_item(mid, name, start, end))
            except Exception as e:
                print("acgo next_data parse error", e)

        if not out:
            blocks = re.findall(r'(ACGO[^<>"]{1,40}赛#?\d+|ACGO[^<>"]{1,40}赛)', html)
            times = re.findall(r'(\d{4}-\d{2}-\d{2} \d{2}:\d{2})\s*~\s*(\d{4}-\d{2}-\d{2} \d{2}:\d{2})', html)
            for idx, name in enumerate(blocks):
                if idx >= len(times):
                    break
                t_start, t_end = times[idx]
                try:
                    dt1 = datetime.strptime(t_start, "%Y-%m-%d %H:%M").replace(tzinfo=timezone.utc)
                    dt2 = datetime.strptime(t_end, "%Y-%m-%d %H:%M").replace(tzinfo=timezone.utc)
                    start = int(dt1.timestamp()) - 8 * 3600
                    end = int(dt2.timestamp()) - 8 * 3600
                except Exception:
                    continue
                if end < now:
                    continue
                out.append(build_acgo_item(abs(hash(name)) % 1000000, name, start, end))
        return out
    except Exception as e:
        print("acgo html error", e)
        return out

def build_acgo_item(mid, name, start, end):
    if "欢乐赛" in name:
        ctype = "acgo-欢乐赛"
    elif "挑战赛" in name:
        ctype = "acgo-挑战赛"
    elif "巅峰赛" in name:
        ctype = "acgo-巅峰赛"
    elif "嘻哈赛" in name:
        ctype = "acgo-嘻哈赛"
    else:
        ctype = "acgo-其他"
    return {
        "platform": "acgo",
        "id": mid,
        "name": name,
        "start": start,
        "end": end,
        "type": ctype,
        "link": f"https://www.acgo.cn/contest/{mid}"
    }

def format_ics_date(ts):
    return datetime.fromtimestamp(ts, tz=timezone.utc).strftime("%Y%m%dT%H%M%SZ")

def generate_ics(contests):
    lines = [
        "BEGIN:VCALENDAR",
        "VERSION:2.0",
        "PRODID:-//OI Calendar//CN",
        "CALSCALE:GREGORIAN",
    ]
    now_ts = int(time.time())
    for c in contests:
        safe_name = c["name"].replace(",", "\\,")
        lines.extend([
            "BEGIN:VEVENT",
            f"UID:{c['platform']}-{c['id']}@oi-calendar",
            f"DTSTAMP:{format_ics_date(now_ts)}",
            f"DTSTART:{format_ics_date(c['start'])}",
            f"DTEND:{format_ics_date(c['end'])}",
            f"SUMMARY:{safe_name}",
            f"DESCRIPTION:{c['platform']} · {c['type']} · {c['link']}",
            f"URL:{c['link']}",
            "END:VEVENT",
        ])
    lines.append("END:VCALENDAR")
    return "\r\n".join(lines)

if __name__ == "__main__":
    contests = fetch_luogu() + fetch_cf() + fetch_atcoder() + fetch_acgo()
    contests.sort(key=lambda x: x["start"])
    with open("contests.json", "w", encoding="utf-8") as f:
        json.dump(contests, f, ensure_ascii=False, indent=2)
    with open("oi.ics", "w", encoding="utf-8") as f:
        f.write(generate_ics(contests))
    print(f"fetched {len(contests)} contests")