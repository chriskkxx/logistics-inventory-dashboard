import numpy as np, pandas as pd, datetime as dt, random
rng=np.random.default_rng(42); random.seed(42)
# ---------- dim_product ----------
cats={'Pumps':(180,795),'Sneakers':(150,895),'Loafers':(160,850),'Boots':(220,1295),'Sandals':(140,745),'Leather Goods':(260,1650),'Beauty':(18,95)}
lines={'Pumps':['Aria Pump','Stiletto 100','Classic 85','Point Toe','Slingback'],'Sneakers':['Court Low','Court High','Runner','Spike Low','Trainer'],
'Loafers':['Penny','Horsebit','Driver Moc','Tassel','Spike Loafer'],'Boots':['Ankle Boot','Knee Boot','Lug Boot','Chelsea','Combat'],
'Sandals':['Strappy','Platform','Slide','Wedge','Mule'],'Leather Goods':['Tote','Crossbody','Clutch','Card Holder','Backpack'],'Beauty':['Lipstick','Nail Color','Fragrance','Lip Liner','Lip Oil']}
colors=['Black','Nude','Red','White','Silver']
rows=[];i=1
for c,(cost,price) in cats.items():
    for ln in lines[c]:
        for col in rng.choice(colors,3,replace=False):
            p=round(price*rng.uniform(.85,1.2),-1) if c!='Beauty' else round(price*rng.uniform(.9,1.1))
            rows.append(dict(sku=f'SKU{i:04d}',product_name=f'{ln} - {col}',category=c,product_line=ln,color=col,
                 collection=rng.choice(['Core','Seasonal'],p=[.6,.4]),unit_cost_usd=round(p*rng.uniform(.28,.36),2),retail_price_usd=p))
            i+=1
prod=pd.DataFrame(rows)
# ---------- dim_location ----------
loc=pd.DataFrame([
 dict(location_id='DC-NJ',location_name='East Coast 3PL - Secaucus',location_type='3PL DC',country='US',region='US East',partner='Atlas Logistics'),
 dict(location_id='DC-CA',location_name='West Coast 3PL - Ontario CA',location_type='3PL DC',country='US',region='US West',partner='Pacific Fulfillment'),
 dict(location_id='DC-TOR',location_name='Canada 3PL - Mississauga',location_type='3PL DC',country='CA',region='Canada',partner='Maple Freight'),
 dict(location_id='DC-MEX',location_name='Mexico 3PL - Cuautitlan',location_type='3PL DC',country='MX',region='Mexico',partner='Logistica Azteca')])
stores=[('ST-NYC1','Madison Ave','US','US East','DC-NJ'),('ST-NYC2','Hudson Yards','US','US East','DC-NJ'),('ST-MIA','Miami Design District','US','US East','DC-NJ'),
('ST-BOS','Boston','US','US East','DC-NJ'),('ST-CHI','Chicago Oak St','US','US East','DC-NJ'),('ST-LA1','Rodeo Drive','US','US West','DC-CA'),
('ST-LA2','South Coast Plaza','US','US West','DC-CA'),('ST-SF','San Francisco','US','US West','DC-CA'),('ST-LV','Las Vegas','US','US West','DC-CA'),
('ST-TOR','Toronto Yorkville','CA','Canada','DC-TOR'),('ST-VAN','Vancouver','CA','Canada','DC-TOR'),('ST-MEX1','Mexico City Polanco','MX','Mexico','DC-MEX'),('ST-MEX2','Monterrey','MX','Mexico','DC-MEX')]
loc=pd.concat([loc,pd.DataFrame([dict(location_id=a,location_name=f'Boutique - {b}',location_type='Boutique',country=c,region=r,partner='',serving_dc=d) for a,b,c,r,d in stores])],ignore_index=True)
# ---------- dim_carrier ----------
car=pd.DataFrame([dict(carrier_code='UPS',carrier_name='UPS',service='Ground/2Day'),dict(carrier_code='FDX',carrier_name='FedEx',service='Ground/Express'),
 dict(carrier_code='DHL',carrier_name='DHL Express',service='International Express'),dict(carrier_code='CPC',carrier_name='Canada Post / Purolator',service='Expedited'),
 dict(carrier_code='EST',carrier_name='Estafeta',service='Dia Siguiente'),dict(carrier_code='LUX',carrier_name='LuxCourier White Glove',service='White Glove')])
# ---------- calendar ----------
start,end=dt.date(2025,1,1),dt.date(2026,11,30)
days=pd.date_range(start,end,freq='D')
cal=pd.DataFrame({'date':days});cal['year']=cal.date.dt.year;cal['month']=cal.date.dt.month;cal['month_name']=cal.date.dt.strftime('%b')
cal['year_month']=cal.date.dt.strftime('%Y-%m');cal['quarter']='Q'+cal.date.dt.quarter.astype(str);cal['week_start']=(cal.date-pd.to_timedelta(cal.date.dt.weekday,unit='D'));cal['weekday']=cal.date.dt.strftime('%a')
# seasonality
def season(d):
    m=d.month; base={1:.8,2:.95,3:1,4:1,5:1.05,6:.95,7:.85,8:.9,9:1,10:1.05,11:1.35,12:1.5}[m]
    if d.year==2026: base*=1.08
    return base
# ---------- outbound shipments ----------
dc_carriers={'DC-NJ':['UPS','FDX','LUX'],'DC-CA':['UPS','FDX','LUX'],'DC-TOR':['CPC','DHL','UPS'],'DC-MEX':['EST','DHL']}
transit={'UPS':2.6,'FDX':2.3,'LUX':1.5,'DHL':2.8,'CPC':3.1,'EST':3.4}
dc_share={'DC-NJ':.42,'DC-CA':.33,'DC-TOR':.14,'DC-MEX':.11}
catw=np.array([.24,.22,.12,.1,.08,.14,.10]);
pw=prod.category.map(dict(zip(cats.keys(),catw))).values; pw=pw/pw.sum()
st_by_dc={d:[s[0] for s in stores if s[4]==d] for d in dc_share}
out=[];oid=100000
for d in days:
    n=int(rng.poisson(38*season(d.date())* (0.75 if d.weekday()>=5 else 1)))
    for _ in range(n):
        oid+=1;dc=rng.choice(list(dc_share),p=list(dc_share.values()))
        ch=rng.choice(['E-Commerce','Retail Replenishment'],p=[.62,.38])
        dest=rng.choice(st_by_dc[dc]) if ch=='Retail Replenishment' else 'CUSTOMER'
        cr=rng.choice(dc_carriers[dc]) if ch=='E-Commerce' else ('LUX' if dc in('DC-NJ','DC-CA') and rng.random()<.5 else dc_carriers[dc][0])
        sku_idx=rng.choice(len(prod),p=pw); units=int(rng.integers(1,3)) if ch=='E-Commerce' else int(rng.integers(2,13))
        # ship lag: SLA ship within 1 business day
        lag=rng.choice([0,1,2,3,4],p=[.52,.32,.1,.04,.02])
        if d.month in (11,12): lag=min(lag+rng.choice([0,1],p=[.6,.4]),6)
        if dc=='DC-MEX' and rng.random()<.15: lag+=1
        ship=d+pd.Timedelta(days=int(lag))
        promised=d+pd.Timedelta(days=int(1+round(transit[cr])+ (1 if ch=='E-Commerce' else 2)))
        t=max(1,rng.normal(transit[cr],0.9)); 
        if d.month in(11,12): t+=rng.exponential(.7)
        if cr=='EST' and rng.random()<.12: t+=rng.integers(2,5)
        deliv=ship+pd.Timedelta(days=int(round(t)))
        status='Delivered'
        if deliv.date()>end: status='In Transit';deliv=pd.NaT
        out.append([f'SO{oid}',d.date(),ship.date(),promised.date(),None if pd.isna(deliv) else deliv.date(),dc,dest,ch,cr,prod.sku[sku_idx],units,status])
ob=pd.DataFrame(out,columns=['shipment_id','order_date','ship_date','promised_delivery_date','actual_delivery_date','origin_dc','destination','channel','carrier_code','sku','units','status'])
ob=ob.merge(prod[['sku','retail_price_usd']],on='sku');ob['order_value_usd']=(ob.units*ob.retail_price_usd*np.where(ob.channel=='E-Commerce',1,.55)).round(2);ob=ob.drop(columns='retail_price_usd')
# planted data-quality issues
idx=rng.choice(ob.index,60,replace=False); ob.loc[idx,'carrier_code']=ob.loc[idx,'carrier_code'].map({'UPS':'ups','FDX':'FedEx','LUX':'Lux','DHL':'dhl','CPC':'CPC ','EST':'estafeta'})
dl=ob[ob.status=='Delivered'].index; idx=rng.choice(dl,45,replace=False); ob.loc[idx,'actual_delivery_date']=None
dup=ob.sample(35,random_state=1); ob=pd.concat([ob,dup]).sort_values('shipment_id').reset_index(drop=True)
# ---------- inbound POs (from Italy factories) ----------
ib=[];po=5000
for m in pd.date_range(start,'2026-11-01',freq='MS'):
    for dc in dc_share:
        for _ in range(int(rng.integers(6,11))):
            po+=1;sku=prod.sku[rng.choice(len(prod),p=pw)];qty=int(rng.integers(40,260))
            dd=m+pd.Timedelta(days=int(rng.integers(0,27))); planned_lt={'DC-NJ':21,'DC-CA':25,'DC-TOR':24,'DC-MEX':30}[dc]
            eta=dd+pd.Timedelta(days=planned_lt); act=eta+pd.Timedelta(days=int(np.clip(rng.normal(1.5 if dc!='DC-MEX' else 4,3.5),-3,18)))
            recv=int(qty-(rng.integers(1,6) if rng.random()<.07 else 0))
            if act.date()>end: act=pd.NaT;recv=None
            ib.append([f'PO{po}',dd.date(),eta.date(),None if pd.isna(act) else act.date(),dc,sku,qty,recv,rng.choice(['Italy - Milan','Italy - Vigevano','Spain - Elche'],p=[.5,.35,.15])])
inb=pd.DataFrame(ib,columns=['po_id','dispatch_date','planned_arrival_date','actual_receipt_date','dc','sku','qty_shipped','qty_received','origin_factory'])
# ---------- inventory snapshots (month-end) with cycle counts ----------
inv=[]
for me in pd.date_range(start,end,freq='ME'):
    for dc in dc_share:
        for _,p in prod.iterrows():
            base=rng.gamma(2.2,18*dc_share[dc]/0.3)* (1.6 if p.collection=='Core' else 1)
            if p.category=='Beauty': base*=2.5
            oh=int(base)
            if rng.random()<.06: oh=0
            age=rng.choice(['0-90','91-180','181-365','365+'],p=[.55,.25,.13,.07] if p.collection=='Seasonal' else [.65,.22,.09,.04])
            counted=rng.random()<.30
            phys=oh
            if counted and oh>0 and rng.random()<.18: phys=max(0,oh+int(rng.choice([-3,-2,-1,-1,1,2])))
            inv.append([me.date(),dc,p.sku,oh,age,'Y' if counted else 'N',phys if counted else None,round(oh*p.unit_cost_usd,2)])
invs=pd.DataFrame(inv,columns=['snapshot_date','dc','sku','system_on_hand_units','age_bucket_days','cycle_counted','physical_count_units','inventory_value_usd'])
# ---------- returns ----------
ec=ob[(ob.channel=='E-Commerce')&(ob.status=='Delivered')&ob.actual_delivery_date.notna()].drop_duplicates('shipment_id')
r=ec.sample(frac=.11,random_state=3).copy()
r['return_id']=['RT'+s[2:] for s in r.shipment_id]
r['return_received_date']=pd.to_datetime(r.actual_delivery_date)+pd.to_timedelta(rng.integers(5,30,len(r)),unit='D')
r=r[r.return_received_date<=pd.Timestamp(end)]
r['return_reason']=rng.choice(['Size/Fit','Changed Mind','Damaged in Transit','Not as Described','Late Delivery'],len(r),p=[.46,.24,.1,.12,.08])
r['condition']=np.where(r.return_reason=='Damaged in Transit','Damaged',rng.choice(['Resellable','Refurbish','Damaged'],len(r),p=[.8,.13,.07]))
r['units_returned']=1
ret=r[['return_id','shipment_id','sku','origin_dc','return_received_date','return_reason','condition','units_returned']].rename(columns={'origin_dc':'dc'})
ret['return_received_date']=ret.return_received_date.dt.date
# ---------- forecast vs actual (monthly units per DC) ----------
act=ob.drop_duplicates('shipment_id').assign(ym=pd.to_datetime(ob.order_date).dt.strftime('%Y-%m')).groupby(['ym','origin_dc']).units.sum().reset_index()
act['forecast_units']=(act.units*rng.normal(1.03,.09,len(act))).round().astype(int)
fc=act.rename(columns={'ym':'year_month','origin_dc':'dc','units':'_actual'})[['year_month','dc','forecast_units']]
# ---------- 3PL daily productivity ----------
o2=ob.drop_duplicates('shipment_id')
pr=o2.groupby(['ship_date','origin_dc']).agg(lines_shipped=('shipment_id','count'),units_shipped=('units','sum')).reset_index()
pr['labor_hours']=(pr.lines_shipped/rng.normal(9,1.2,len(pr))).clip(4).round(1)
pr=pr.rename(columns={'ship_date':'date','origin_dc':'dc'})
# ---------- write ----------
out_dir='data'
import os; os.makedirs(out_dir,exist_ok=True)
for name,df in [('dim_product',prod),('dim_location',loc),('dim_carrier',car),('dim_date',cal),('fact_outbound_shipments',ob),('fact_inbound_receipts',inb),
 ('fact_inventory_snapshot',invs),('fact_returns',ret),('fact_forecast',fc),('fact_3pl_productivity',pr)]:
    df.to_csv(f'{out_dir}/{name}.csv',index=False); print(name,len(df))
