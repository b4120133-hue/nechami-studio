#!/usr/bin/env python3
"""Shabbat times for Jerusalem, Tel Aviv and Beit Shemesh for the Friday given (default: this coming Friday).
usage: zmanim.py [YYYY-MM-DD of the Friday]  -> prints JSON {"date","cities":[{"name","candles","havdalah"}]}
Calibrated to the common Israeli luach (kipa.co.il): candles = sunset(sea level) - 36 (Jerusalem, = 40 min before its visible sunset) / -22 (Tel Aviv) / -27 (Beit Shemesh);
havdalah = sun 8.5° below the horizon on Saturday evening."""
import sys, math, json, datetime
from zoneinfo import ZoneInfo
TZ=ZoneInfo("Asia/Jerusalem")
CITIES=[("ירושלים",31.778,35.235,36),("תל אביב",32.0853,34.7818,22),("בית שמש",31.7470,34.9881,27)]
def sun_time(d,lat,lon,zen,rise=False):
    n=d.timetuple().tm_yday; g=2*math.pi/365*(n-1+0.5)
    eq=229.18*(0.000075+0.001868*math.cos(g)-0.032077*math.sin(g)-0.014615*math.cos(2*g)-0.040849*math.sin(2*g))
    dec=0.006918-0.399912*math.cos(g)+0.070257*math.sin(g)-0.006758*math.cos(2*g)+0.000907*math.sin(2*g)-0.002697*math.cos(3*g)+0.00148*math.sin(3*g)
    la=math.radians(lat); ha=math.degrees(math.acos(math.cos(math.radians(zen))/(math.cos(la)*math.cos(dec))-math.tan(la)*math.tan(dec)))
    m=720-4*(lon+(ha if rise else -ha))-eq
    return (datetime.datetime(d.year,d.month,d.day,tzinfo=datetime.timezone.utc)+datetime.timedelta(minutes=m)).astimezone(TZ)
def hm(t): t=t+datetime.timedelta(seconds=30); return t.strftime("%H:%M")
if len(sys.argv)>1: fri=datetime.date.fromisoformat(sys.argv[1])
else:
    t=datetime.datetime.now(TZ).date(); fri=t+datetime.timedelta(days=(4-t.weekday())%7)
sat=fri+datetime.timedelta(days=1)
out={"date":fri.isoformat(),"cities":[]}
for name,lat,lon,before in CITIES:
    out["cities"].append({"name":name,"candles":hm(sun_time(fri,lat,lon,90.833)-datetime.timedelta(minutes=before)),"havdalah":hm(sun_time(sat,lat,lon,98.5))})
print(json.dumps(out,ensure_ascii=False))
