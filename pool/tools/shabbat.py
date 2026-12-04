#!/usr/bin/env python3
"""Is Shabbat over in Jerusalem right now?  Prints  OVER  or  NOT_YET <HH:MM of tzeit>  (Israel time).
Tzeit Shabbat = sunset + 40 minutes (the common Jerusalem luach). Usage: shabbat.py [minutes_after_sunset]"""
import sys, math, datetime
from zoneinfo import ZoneInfo
LAT, LON, TZ = 31.778, 35.235, ZoneInfo("Asia/Jerusalem")
def sunset(d):
    n = d.timetuple().tm_yday; g = 2*math.pi/365*(n-1+0.5)
    eq = 229.18*(0.000075+0.001868*math.cos(g)-0.032077*math.sin(g)-0.014615*math.cos(2*g)-0.040849*math.sin(2*g))
    dec = 0.006918-0.399912*math.cos(g)+0.070257*math.sin(g)-0.006758*math.cos(2*g)+0.000907*math.sin(2*g)-0.002697*math.cos(3*g)+0.00148*math.sin(3*g)
    la = math.radians(LAT); ha = math.degrees(math.acos(math.cos(math.radians(90.833))/(math.cos(la)*math.cos(dec))-math.tan(la)*math.tan(dec)))
    utc_min = 720-4*(LON-ha)-eq
    return datetime.datetime(d.year,d.month,d.day,tzinfo=datetime.timezone.utc)+datetime.timedelta(minutes=utc_min)
mins = float(sys.argv[1]) if len(sys.argv)>1 else 40
now = datetime.datetime.now(TZ)
if now.weekday()!=5:  # not Saturday (Mon=0 … Sat=5)
    print("OVER" if now.weekday()!=4 or now.hour<12 else "NOT_YET"); sys.exit()
tz = (sunset(now.date())+datetime.timedelta(minutes=mins)).astimezone(TZ)
print("OVER" if now>=tz else "NOT_YET "+tz.strftime("%H:%M"))
