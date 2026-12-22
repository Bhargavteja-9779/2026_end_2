import urllib.request, urllib.parse, json, statistics as st, datetime as dt, time, sys
import xml.etree.ElementTree as ET
B="https://eutils.ncbi.nlm.nih.gov/entrez/eutils/"
J=["Bioinformatics","Brief Bioinform","Nucleic Acids Res","Gigascience","J Am Med Inform Assoc","NAR Genom Bioinform","Database (Oxford)",
"Comput Biol Med","Comput Methods Programs Biomed","J Biomed Inform","Artif Intell Med","Comput Struct Biotechnol J","IEEE J Biomed Health Inform",
"J Cheminform","BMC Bioinformatics","Sci Data","NPJ Digit Med","Bioresour Technol","Water Res","J Hazard Mater","Sci Total Environ",
"Int J Biol Macromol","Food Chem","Neural Netw","Expert Syst Appl","Appl Soft Comput","ISA Trans","Ultrasonics","J Chem Inf Model","J Big Data"]
def get(u):
    for i in range(4):
        try: return urllib.request.urlopen(u,timeout=60).read()
        except Exception as e: err=e; time.sleep(2*(i+1))
    raise err
def d(e): return dt.date(int(e.findtext("Year")),int(e.findtext("Month")),int(e.findtext("Day")))
out={}
for j in J:
    try:
        q=urllib.parse.urlencode(dict(db="pubmed",term=f'"{j}"[ta] AND 2026/01/01:2026/11/30[dp] AND journal article[pt]',retmax=200,retmode="json"))
        ids=json.loads(get(B+"esearch.fcgi?"+q))["esearchresult"]["idlist"]; time.sleep(.4)
        if not ids: print(j,"no records"); continue
        r=ET.fromstring(get(B+"efetch.fcgi?"+urllib.parse.urlencode(dict(db="pubmed",id=",".join(ids),retmode="xml")))); time.sleep(.4)
        x=[]
        for h in r.iter("History"):
            m={p.get("PubStatus"):p for p in h}
            if "received" in m and "accepted" in m:
                n=(d(m["accepted"])-d(m["received"])).days
                if n>0: x.append(n)
        if len(x)<10: print(f"{j:32s} n={len(x)} insufficient dates"); continue
        qs=st.quantiles(x,n=4); out[j]=dict(n=len(x),q1=qs[0],median=qs[1],q3=qs[2],share_le72=sum(v<=72 for v in x)/len(x))
        print(f"{j:32s} n={len(x):3d} median={qs[1]:5.0f} IQR={qs[0]:.0f}-{qs[2]:.0f} <=72d={out[j]['share_le72']:.0%}",flush=True)
    except Exception as e: print(j,"ERR",repr(e)[:150],flush=True)
json.dump(out,open("timeline.json","w"),indent=1)
