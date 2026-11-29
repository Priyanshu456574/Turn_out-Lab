"""Directional pilot decisions and evidence-adjusted base forecast; no external AI needed."""
import math
FIELDS=('identified','registrations','optouts','clubs','spend','treatment_n','control_n','treatment_success','control_success','treatment_arrivals','control_arrivals')
IDS=('B1','B2','B3','B4','B5')
def validate_experiments(rows):
    if not isinstance(rows,list) or len(rows)>5: raise ValueError('At most five pilot records')
    seen=set()
    for r in rows:
        if not isinstance(r,dict) or r.get('bet') not in IDS or r['bet'] in seen: raise ValueError('Unique valid pilot campaign required')
        seen.add(r['bet'])
        if any(type(r.get(k)) is not int or not 0<=r[k]<=10000000 for k in FIELDS): raise ValueError('Pilot fields must be nonnegative whole numbers')
        if r['registrations']>r['identified'] or r['optouts']> (r['treatment_n'] if r['bet'] in ('B2','B3') else r['identified']): raise ValueError('Registrations/opt-outs exceed audience')
        for group in ('treatment','control'):
            if max(r[group+'_success'],r[group+'_arrivals'])>r[group+'_n']: raise ValueError('Pilot outcomes exceed group size')
        if r['bet']=='B2' and r['treatment_n']+r['control_n']>300: raise ValueError('Recovery pilot exceeds 300 assumed eligible contacts')
        if r['bet']=='B3' and r['treatment_n']+r['control_n']>1000: raise ValueError('Concierge pilot exceeds 1,000 assumed eligible contacts')

def assess(plan, pilots):
    validate_experiments(pilots); by={r['bet']:r for r in pilots}; results=[]
    for b in plan['bets']:
        k=b['id']; p=by.get(k); d={'bet':k,'name':b['name'],'status':'WAIT','reason':'No adequate pilot data; retain planning assumption.','adjusted_attendees':b['attended'],'planned_attendees':b['attended'],'projected_cpa':None,'lift_pp':None,'final_lift_pp':None}
        if k=='B5': d.update(status='STOP',reason='Unfunded alternative; require measurable sponsor-funded pilot and evidence before reconsideration.');results.append(d);continue
        if not p: results.append(d);continue
        denom=p['treatment_n'] if k in ('B2','B3') else p['identified']; opt=100*p['optouts']/denom if denom else None
        if opt is not None and opt>8: d.update(status='STOP',reason='Opt-out rate above 8%; pause outreach immediately.');results.append(d);continue
        if k in ('B1','B4'):
            ready=(p['clubs']>=4 and p['identified']>=100 if k=='B1' else p['registrations']>=50) and p['spend']>0
            if not ready:results.append(d);continue
            rr=p['registrations']/p['identified'] if p['identified'] else 0
            downstream=b['attended']/b['regs'] if b['regs'] else 0
            expected=p['registrations']*downstream
            cpa=p['spend']/expected if expected else math.inf
            # Estimate the full planned budget's yield using pilot registrations per rupee; do not exceed planned audience.
            pred=min(b['people'],p['identified']*b['budget']/p['spend'])*rr*downstream
            d.update(adjusted_attendees=round(pred),projected_cpa=round(cpa,2) if math.isfinite(cpa) else None)
            if (k=='B1' and (rr<.4 or cpa>180)) or (k=='B4' and cpa>250):status='STOP'
            elif (k=='B1' and rr>=.64 and cpa<=125 or k=='B4' and cpa<=150) and opt is not None and opt<=5:status='SCALE PROVISIONALLY'
            else:status='CHANGE'
            d.update(status=status,reason=f'Pilot registration rate {rr*100:.1f}%; projected CPA '+(f'₹{cpa:.2f}' if math.isfinite(cpa) else 'undefined (zero projected arrivals)')+'. Uses assumed downstream conversion; not measured incremental attendance.')
        else:
            tn,cn=p['treatment_n'],p['control_n']; minimum=100 if k=='B2' else 200
            if not tn or not cn or tn+cn<minimum:results.append(d);continue
            lift=p['treatment_success']/tn-p['control_success']/cn; d['lift_pp']=round(lift*100,2)
            if k=='B2':
                downstream=b['attended']/b['regs'] if b['regs'] else 0
                d['adjusted_attendees']=round(max(0,lift)*300*downstream)
            # Concierge arrival-plan lift is only a proxy. No attendance recalibration from this proxy.
            status='STOP' if lift<.03 else 'SCALE PROVISIONALLY' if lift>=.10 and opt is not None and opt<=5 else 'CHANGE'
            d.update(status=status,reason=f'Observed early-signal lift {lift*100:.1f}pp; directional only, not statistically validated. '+('Recovery projection uses assumed downstream conversion.' if k=='B2' else 'Arrival-plan lift does not prove attendance lift; keep attendance assumption.'))
        # Do not imply stopping erases already-acquired attendance. Directional estimate is full-budget scenario, not an execution command.
        results.append(d)
    uncapped=plan['carryover']['attended']+plan['carryover']['walkins']+sum(r['adjusted_attendees'] for r in results)
    return {'rows':results,'base_uncapped':uncapped,'base_capacity_adjusted':min(uncapped,plan['capacity']),'note':'Directional full-budget base scenario using simulated pilot inputs. Separate from committed plan; assumes distinct cohorts and comparable productivity. No automatic spending or task changes. Concierge proxy is not actual attendance.'}
