"""Rebuild the DryScout calendar from the ten pinned NOAA detail archives. Python 3.10+."""
from __future__ import annotations
from pathlib import Path
import csv,gzip,hashlib,datetime,collections,json,zipfile,io,sys
D=Path(__file__).resolve().parent
RAW=D/'snapshot'
NOAA='https://www.ncei.noaa.gov/pub/data/swdi/stormevents/csvfiles/'
SOURCE='https://www.ncei.noaa.gov/stormevents/'
START,END=2016,2025
YEAR=range(START,END+1)
MONTH=range(1,13)
CODES=dict(zip('01 02 04 05 06 08 09 10 11 12 13 15 16 17 18 19 20 21 22 23 24 25 26 27 28 29 30 31 32 33 34 35 36 37 38 39 40 41 42 44 45 46 47 48 49 50 51 53 54 55 56 96 97 98 99'.split(),
'AL AK AZ AR CA CO CT DE DC FL GA HI ID IL IN IA KS KY LA ME MD MA MI MN MS MO MT NE NV NH NJ NM NY NC ND OH OK OR PA RI SC SD TN TX UT VT VA WA WV WI WY VI AS GU PR'.split(),strict=True))
PLANO={'TX-085','TX-121'}
ORDER='area_id state state_name noaa_state_code noaa_cz_code noaa_area_name'.split()
FIELDS='event_id episode_id start_date event_type area_id'.split()
METRICS='reports floods flash_floods episodes start_dates'.split()
BASE='https://waterdamagerestorationplanotexas.com'
PATH='/data/flood-calendar/'
DOCS='/data/flood-api/'
URL=BASE+PATH
API=BASE+'/api/v1/'
LIC='https://creativecommons.org/licenses/by/4.0/'
def csvout(path,fields,rows):
    with path.open('w',encoding='utf-8',newline='') as f:
        w=csv.writer(f,lineterminator='\n'); w.writerow(fields); w.writerows(rows)
def readrows(path):
    with path.open(encoding='utf-8-sig',newline='') as f: return list(csv.DictReader(f))
def checksum(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()
def extract(directories,output):
    records=[]; sources=[]; ids=set(); areas={}
    for year in YEAR:
        filename=f'StormEvents_details-ftp_v1.0_d{year}_c20261119.csv.gz'
        path=next((d/filename for d in directories if (d/filename).is_file()),None)
        if not path: raise FileNotFoundError(filename)
        start=len(ids)
        with gzip.open(path,'rt',encoding='utf-8-sig',errors='replace',newline='') as f:
            for r in csv.DictReader(f):
                if r['CZ_TYPE']!='C' or r['EVENT_TYPE'] not in {'Flood','Flash Flood'}: continue
                state=r['STATE_FIPS'].zfill(2); area=r['CZ_FIPS'].zfill(3)
                code=CODES[state]; key=code+'-'+area
                unit=[key,code,r['STATE'].title(),state,area,r['CZ_NAME']]
                assert areas.setdefault(key,unit)==unit and area.isdigit()
                assert all(x and not x.startswith(('=','+','-','@')) and '\ufffd' not in x for x in unit)
                date=datetime.date(int(r['BEGIN_YEARMONTH'][:4]),int(r['BEGIN_YEARMONTH'][4:]),int(r['BEGIN_DAY']))
                eid=int(r['EVENT_ID']); ep=int(r['EPISODE_ID'])
                assert eid not in ids and date.year==year and ep>0
                ids.add(eid);records.append([eid,ep,date.isoformat(),r['EVENT_TYPE'],key])
        sources.append([year,NOAA+filename,checksum(path),len(ids)-start])
    assert len(areas)==3133 and len(records)==69541
    output.mkdir(exist_ok=True,parents=True)
    csvout(output/'events.csv',FIELDS, sorted(records,key=lambda e:(e[2],e[0])))
    csvout(output/'locations.csv',ORDER,sorted(areas.values()))
    csvout(output/'sources.csv','year archive_url sha256 reports'.split(),sources)
def summary(records):
    flash=sum(r['event_type']=='Flash Flood' for r in records)
    return dict(reports=len(records),floods=len(records)-flash,flash_floods=flash,
                episodes=len({r['episode_id'] for r in records}),start_dates=len({r['start_date'] for r in records}))
def bins(rows):
    by=collections.defaultdict(list)
    for r in rows:by[r['start_date'][:7]].append(r)
    return by
def monthly(groups):
    for k in sorted(groups):
        by=bins(groups[k])
        for y in YEAR:
            for m in MONTH:
                ym=f'{y}-{m:02}'
                yield [k,ym,*summary(by[ym]).values()]
def snapshot(location=RAW):
    events=readrows(location/'events.csv')
    locations=readrows(location/'locations.csv')
    regions=collections.defaultdict(list);states=collections.defaultdict(list)
    for r in events:
        k=r['area_id']; regions[k].append(r);states[k[:2]].append(r)
        r['event_id']=int(r['event_id']);r['episode_id']=int(r['episode_id'])
    assert len(events)==69541==len({r['event_id'] for r in events})
    assert len(states)==55 and len(regions)==3133
    assert {r['area_id'] for r in locations}==set(regions)
    return events,locations,regions,states
def tables(location,output):
    events,locations,groups,states=snapshot(location)
    output.mkdir(exist_ok=True,parents=True)
    for name in ['events.csv','sources.csv']:
        if output!=location: (output/name).write_bytes((location/name).read_bytes())
    csvout(output/'areas.csv',ORDER+METRICS,([*a.values(),*summary(groups[a['area_id']]).values()] for a in locations))
    csvout(output/'area_months.csv',['area_id','month',*METRICS],monthly(groups))
    lookup={a['state']:a['state_name'] for a in locations}
    csvout(output/'states.csv',['state','state_name','area_count',*METRICS],([s,lookup[s],sum(a['state']==s for a in locations),*summary(states[s]).values()] for s in sorted(states)))
    return events,locations,groups,states
if __name__=='__main__':
    if len(sys.argv)<3: raise SystemExit('Run python3 atlas.py OUTPUT_DIRECTORY NOAA_DIRECTORY [OTHER_NOAA_DIRECTORY ...]')
    out=Path(sys.argv[1])
    extract([Path(p) for p in sys.argv[2:]],out)
    tables(out,out)
    print('Wrote 69,541 NOAA event records, 3,133 reporting areas and 375,960 monthly rows.')
