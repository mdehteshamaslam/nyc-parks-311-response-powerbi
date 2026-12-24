"""Reproducible NYC Parks service request extract and transformation.
Usage: python scripts/clean.py [--download] (download refreshes a mutable source).
"""
from pathlib import Path
import argparse, json, hashlib, urllib.request, urllib.parse
import numpy as np
import pandas as pd
R=Path(__file__).resolve().parents[1]
for p in ('raw','data','quality'): (R/p).mkdir(exist_ok=True)
rawfile=R/'raw/dpr_2025_q2.csv'
provenance=R/'raw/provenance.json'
args=argparse.ArgumentParser();args.add_argument('--download',action='store_true');args=args.parse_args()
WHERE="agency='DPR' AND created_date >= '2025-04-01T00:00:00' AND created_date < '2025-07-01T00:00:00'"
BASE='https://data.cityofnewyork.us/resource/erm2-nwe9'
if args.download:
    from datetime import datetime
    from zoneinfo import ZoneInfo
    params={'$select':'unique_key,created_date,closed_date,agency,complaint_type,borough,status','$where':WHERE,'$order':'unique_key ASC','$limit':50000}
    u=BASE+'.csv?'+urllib.parse.urlencode(params)
    c=BASE+'.json?'+urllib.parse.urlencode({'$select':'count(*)','$where':WHERE})
    with urllib.request.urlopen(c,timeout=120) as resp: count=resp.read()
    with urllib.request.urlopen(u,timeout=120) as resp: content=resp.read()
    (R/'raw/count.json').write_bytes(count)
    rawfile.write_bytes(content)
    provenance.write_text(json.dumps({'retrieval_date':datetime.now(ZoneInfo('Asia/Kolkata')).date().isoformat(),'dataset_url':'https://data.cityofnewyork.us/Social-Services/311-Service-Requests-from-2020-to-Present/erm2-nwe9/about_data','extract_url':u,'count_url':c,'source_count':int(json.loads(count)[0]['count']),'sha256':hashlib.sha256(content).hexdigest()},indent=2))
meta=json.loads(provenance.read_text())
assert hashlib.sha256(rawfile.read_bytes()).hexdigest()==meta['sha256']
source=pd.read_csv(rawfile,dtype=str,keep_default_na=False)
assert len(source)==meta['source_count'] and len(source)<50000, 'Extract incomplete. If updated count exceeds 50k, paginate by unique key.'
assert list(source.columns)==['unique_key','created_date','closed_date','agency','complaint_type','borough','status']
def profile(d,name):
    pd.DataFrame([{'field':c,'rows':len(d),'null_or_blank':int((d[c].isna() | d[c].astype(str).str.strip().eq('')).sum()),'distinct_nonblank':int(d.loc[d[c].notna()&d[c].astype(str).str.strip().ne(''),c].nunique())} for c in d]).to_csv(R/'quality'/name,index=False)
profile(source,'before_profile.csv')
d=source.apply(lambda c:c.str.strip())
dups=int(d.duplicated().sum());d=d.drop_duplicates()
assert d.unique_key.ne('').all()
assert not d.unique_key.duplicated().any(), 'Conflicting duplicate request IDs; inspect before publishing.'
assert d.agency.eq('DPR').all()
created=pd.to_datetime(d.created_date,errors='coerce',format='mixed')
closed=pd.to_datetime(d.closed_date.replace('',pd.NA),errors='coerce',format='mixed')
assert created.notna().all() and created.ge(pd.Timestamp('2025-04-01')).all() and created.lt(pd.Timestamp('2025-07-01')).all()
raw_closed_parse_fail=int((d.closed_date.ne('')&closed.isna()).sum())
hours=(closed-created).dt.total_seconds()/3600
negative=int(hours.lt(0).sum())
d['CreatedDate']=created.dt.strftime('%Y-%m-%d')
d['Borough']=d.borough.replace('','Unspecified').str.title()
d['Problem']=d.complaint_type.replace('','Unspecified')
d['Status']=d.status.replace('','Unspecified').str.title()
d['ClosedFlag']=d.Status.eq('Closed').astype(int)
d['DurationValid']=((d.ClosedFlag==1)&hours.notna()&hours.ge(0)).astype(int)
d['DurationHours']=hours.where(d.DurationValid.eq(1))
d['Within7Flag']=(d.DurationValid.eq(1)&d.DurationHours.le(168)).astype(int)
d['Over30Flag']=(d.DurationValid.eq(1)&d.DurationHours.gt(720)).astype(int)
# Retain legitimate long delays; never replace missing durations with zero or winsorize.
d['ClosedTimestamp']=closed.dt.strftime('%Y-%m-%dT%H:%M:%S')
d['CreatedTimestamp']=created.dt.strftime('%Y-%m-%dT%H:%M:%S')
boroughs=sorted(d.Borough.unique());problems=sorted(d.Problem.unique())
bmap={v:i+1 for i,v in enumerate(boroughs)};pmap={v:i+1 for i,v in enumerate(problems)}
d['BoroughKey']=d.Borough.map(bmap);d['ProblemKey']=d.Problem.map(pmap)
fact=d[['unique_key','CreatedDate','CreatedTimestamp','ClosedTimestamp','BoroughKey','ProblemKey','Status','ClosedFlag','DurationValid','DurationHours','Within7Flag','Over30Flag']].rename(columns={'unique_key':'RequestKey'})
fact.to_csv(R/'data/FactRequest.csv',index=False,float_format='%.9f')
pd.DataFrame({'BoroughKey':list(bmap.values()),'Borough':boroughs}).to_csv(R/'data/DimBorough.csv',index=False)
pd.DataFrame({'ProblemKey':list(pmap.values()),'Problem':problems}).to_csv(R/'data/DimProblem.csv',index=False)
calendar=pd.DataFrame({'Date':pd.date_range('2025-04-01','2025-06-30')})
calendar['Month']=calendar.Date.dt.strftime('%Y-%m');calendar['MonthName']=calendar.Date.dt.strftime('%B');calendar['WeekStart']=calendar.Date-pd.to_timedelta(calendar.Date.dt.weekday,unit='D')
calendar.to_csv(R/'data/DimDate.csv',index=False)
profile(fact,'after_profile.csv')
def summarize(field):
    g=d.groupby(field).agg(Requests=('unique_key','size'),MarkedClosed=('ClosedFlag','sum'),ValidDurations=('DurationValid','sum'),Within7=('Within7Flag','sum'),Over30=('Over30Flag','sum'),MedianHours=('DurationHours','median')).reset_index()
    g['NotMarkedClosed']=g.Requests-g.MarkedClosed
    g['ClosedRate']=g.MarkedClosed/g.Requests;g['Within7All']=g.Within7/g.Requests;g['MedianDays']=g.MedianHours/24
    return g.sort_values('Requests',ascending=False)
summarize('Problem').to_csv(R/'quality/problem_summary.csv',index=False)
summarize('Borough').to_csv(R/'quality/borough_summary.csv',index=False)
d['Month']=d.CreatedDate.str[:7];summarize('Month').to_csv(R/'quality/month_summary.csv',index=False)
assert fact.RequestKey.is_unique and fact.BoroughKey.notna().all() and fact.ProblemKey.notna().all()
assert fact.loc[fact.DurationValid.eq(1),'DurationHours'].notna().all()
assert fact.loc[fact.DurationValid.eq(0),'DurationHours'].isna().all()
assert fact.Within7Flag.le(fact.DurationValid).all() and fact.Over30Flag.le(fact.DurationValid).all()
s={'source_rows':len(source),'source_count_api':meta['source_count'],'raw_exact_duplicate_rows':dups,'fact_rows':len(fact),'duplicate_fact_keys':int(fact.RequestKey.duplicated().sum()),'missing_created':int(created.isna().sum()),'raw_blank_closed_date':int(d.closed_date.eq('').sum()),'closed_parse_failures':raw_closed_parse_fail,'negative_duration_records':negative,'status_counts':{k:int(v) for k,v in d.Status.value_counts().items()},'closed_timestamp_nonclosed_status':int((closed.notna()&d.ClosedFlag.eq(0)).sum()),'closed_status_missing_or_invalid_duration':int((d.ClosedFlag.eq(1)&d.DurationValid.eq(0)).sum()),'unspecified_borough':int(d.Borough.eq('Unspecified').sum()),'valid_durations':int(d.DurationValid.sum()),'missing_analytical_duration':int(d.DurationHours.isna().sum()),'marked_closed':int(d.ClosedFlag.sum()),'not_marked_closed':int((1-d.ClosedFlag).sum()),'within_7d_all':int(d.Within7Flag.sum()),'over_30d_valid_closed':int(d.Over30Flag.sum()),'median_hours':float(d.DurationHours.median()),'max_hours':float(d.DurationHours.max()),'min_hours':float(d.DurationHours.min()),'closed_rate':float(d.ClosedFlag.mean()),'within_7d_rate_all':float(d.Within7Flag.mean()),'source_sha256':meta['sha256'],'retrieval_date':meta['retrieval_date']}
(R/'quality/quality_report.json').write_text(json.dumps(s,indent=2))
# Compact non-identifying browser extract: creation day offset, borough/problem indices, closed flag, valid elapsed seconds.
arr=[]
for r in d.itertuples():
    day=(pd.Timestamp(r.CreatedDate)-pd.Timestamp('2025-04-01')).days
    arr.append([day,int(r.BoroughKey)-1,int(r.ProblemKey)-1,int(r.ClosedFlag),None if pd.isna(r.DurationHours) else round(r.DurationHours*3600)])
payload={'boroughs':boroughs,'problems':problems,'records':arr,'retrieved':meta['retrieval_date']}
template=R/'scripts/dashboard.template.html'
if template.exists(): (R/'index.html').write_text(template.read_text().replace('__PAYLOAD__',json.dumps(payload,separators=(',',':')).replace('</','<\\/')))
print(json.dumps(s,indent=2))
