import streamlit as st
import pandas as pd
import numpy as np
from pathlib import Path

st.set_page_config(page_title="SpendOptix | Inventory Explorer", page_icon="📊", layout="wide")
DATA = Path(__file__).parent / "inventory.csv"

LANGS = ["Hindi", "English", "Tamil", "Telugu", "Kannada", "Malayalam", "Bengali", "Marathi", "Punjabi", "Gujarati", "Odia", "Assamese"]
METROS = ["Delhi NCR", "Mumbai", "Bengaluru", "Hyderabad", "Chennai", "Kolkata", "Pune", "Ahmedabad"]

def enrich(raw):
    rows=[]
    for _, r in raw.iterrows():
        name=str(r.property_name).strip(); typ=str(r.type).strip(); cpm=float(r.cpm_inr); mau=int(r.monthly_users)
        low=name.lower()
        if "aaj tak" in low: name="Aaj Tak"; category="News"; langs=["Hindi"]; affinity=["News followers"]
        elif "hotstar" in low: category="Entertainment"; langs=LANGS[:]; affinity=["Cricket fans","Movie buffs","Family viewers"]
        elif "zee5" in low: category="Entertainment"; langs=["Hindi","English","Tamil","Telugu","Kannada","Malayalam","Bengali","Marathi"]; affinity=["Movie buffs","Family viewers"]
        elif "jio" in low and "tv" in low: category="Entertainment"; langs=["Hindi","English","Tamil","Telugu","Kannada","Malayalam","Bengali","Marathi"]; affinity=["TV viewers","News followers"]
        elif "sun nxt" in low: category="Entertainment"; langs=["Tamil","Telugu","Malayalam","Kannada"]; affinity=["Movie buffs","Regional content viewers"]
        elif "viki" in low: category="Entertainment"; langs=["English","Hindi"]; affinity=["Movie buffs","Drama fans"]
        elif "plex" in low or "movieark" in low: category="Entertainment"; langs=["English","Hindi"]; affinity=["Movie buffs"]
        elif "drama" in low or "soda reels" in low: category="Entertainment"; langs=["Hindi","English"]; affinity=["Drama fans","Young adults"]
        elif "coolita" in low or "tcl" in low or "samsung" in low or "xiaomi" in low or "setup box" in low or "browsertv" in low: category="Entertainment"; langs=["Hindi","English"]; affinity=["Smart TV viewers","Movie buffs"]
        elif "moneycontrol" in low: category="Finance"; langs=["English","Hindi"]; affinity=["Investors","Business decision makers","Auto intenders"]
        elif "cricbuzz" in low: category="Sports"; langs=["English","Hindi","Tamil","Telugu","Kannada","Marathi","Bengali"]; affinity=["Cricket fans","Sports followers"]
        elif any(x in low for x in ["aajtak.in","navbharat","hindustantimes","livehindustan","jagran","eenadu","newsbytes"]):
            category="News"; langs=["Hindi","English"] if not "eenadu" in low else ["Telugu"]; affinity=["News followers","Current affairs"]
        elif "learncbse" in low: category="Education"; langs=["English","Hindi"]; affinity=["Students","Parents"]
        else: category="Entertainment"; langs=["Hindi","English"]; affinity=["General entertainment"]
        if typ=="Web": platform=["Web"]; env="Web/mWeb"; media=["Display"]
        elif typ=="CTV": platform=["CTV/Smart TV"]; env="CTV"; media=["Video"]
        else: platform=["Android","iOS"]; env="OTT"; media=["Video"]
        # Explicit heuristic priors; property-specific adjustments, not observed audience research.
        gender_male=0.54 if category in ["Sports","Finance"] else 0.50 if category=="News" else 0.47
        if "cricbuzz" in low: gender_male=.68
        if "moneycontrol" in low: gender_male=.64
        if "drama" in low or "soda reels" in low: gender_male=.40
        gender=[round(gender_male*100), round((1-gender_male)*100-8), 8]
        age=[18,34,25,14,9] if category in ["Sports","Gaming"] else [16,30,24,17,13] if category in ["News","Finance"] else [24,34,21,13,8]
        if "drama" in low or "soda reels" in low: age=[32,38,17,8,5]
        income=[12,23,31,22,12] if category in ["Finance","News"] else [10,24,32,22,12]
        metro_share=.34 if typ=="Web" else .38 if typ=="OTT" else .42
        if category=="Finance": metro_share=.48
        if category=="Regional": metro_share=.28
        floor=round(cpm*.70,2)
        # A modest metro reach estimate; all audience inputs remain modelled.
        metro_users=round(mau*metro_share)
        reach_w25_34=round(metro_users*(gender[1]/100)*(age[1]/100))
        geography="National; Top 8 metros"
        if "sun nxt" in low or "eenadu" in low: geography="National; Top 8 metros; South India concentration"
        confidence="Low" if typ in ["OTT","CTV"] else "Low"
        rows.append({"Property":name,"Type":typ,"Platform":platform,"Media type":media,"Environment":env,"Geography":geography,"Content category":category,"Languages":langs,"CPM (₹)":cpm,"Floor CPM (₹)":floor,"Monthly users":mau,"Metro share %":round(metro_share*100),"Estimated metro users":metro_users,"Male %":gender[0],"Female %":gender[1],"Gender unknown %":gender[2],"Age 18–24 %":age[0],"Age 25–34 %":age[1],"Age 35–44 %":age[2],"Age 45–54 %":age[3],"Age 55+ %":age[4],"HHI Premium %":income[0],"HHI Upper-middle %":income[1],"HHI Middle %":income[2],"HHI Lower-middle %":income[3],"HHI Value %":income[4],"Affinities":affinity,"Est. women 25–34 metro reach":max(1,reach_w25_34),"Confidence":confidence,"Status":"Estimated audience attributes"})
    df=pd.DataFrame(rows)
    # Merge duplicate naming variants within same type only.
    df["Property"] = df["Property"].replace({"Jiotv+":"JioTV+"})
    return df

raw=pd.read_csv(DATA)
df=enrich(raw)

st.title("📊 Digital Inventory Explorer")
st.caption("India • OTT, CTV, app & web planning | Prototype using supplied 30-row rate-card dataset")
st.info("Audience splits, metro share, floor CPM and derived reach are heuristic estimates for planning demonstration—not publisher-verified audience data or guaranteed campaign delivery.")

# Sidebar filters are committed together with Apply; selections persist across reruns.
st.sidebar.header("Inventory filters")
platforms=sorted({x for a in df.Platform for x in a})
medias=sorted({x for a in df["Media type"] for x in a})
envs=sorted(df.Environment.unique())
geos=["National","Top 8 metros","South India concentration"]
cats=sorted(df["Content category"].unique())
languages=sorted({x for a in df.Languages for x in a})
affinities=sorted({x for a in df.Affinities for x in a})
min_cpm,max_cpm=int(df["Floor CPM (₹)"].min()),int(df["CPM (₹)"].max())
with st.sidebar.form("inventory_filters"):
    sel_platform=st.multiselect("Platform",platforms,key="f_platform")
    sel_media=st.multiselect("Media type",medias,key="f_media")
    sel_env=st.multiselect("Environment",envs,key="f_env")
    sel_geo=st.multiselect("Geography",geos,key="f_geo")
    sel_cat=st.multiselect("Content category",cats,key="f_cat")
    sel_lang=st.multiselect("Language",languages,key="f_lang")
    cpm_range=st.slider("Floor CPM range (₹)",min_cpm,max_cpm,(min_cpm,max_cpm),key="f_cpm")
    st.sidebar.divider(); st.sidebar.markdown("**Audience filters**")
    sel_aff=st.multiselect("Affinity",affinities,key="f_aff")
    gender=st.selectbox("Gender",["Any","Female","Male"],key="f_gender")
    age=st.selectbox("Age band",["Any","18–24","25–34","35–44","45–54","55+"],key="f_age")
    hhi=st.selectbox("Household income",["Any","Premium","Upper-middle","Middle","Lower-middle","Value"],key="f_hhi")
    applied=st.form_submit_button("Apply filters",use_container_width=True)
if st.sidebar.button("Clear all filters",use_container_width=True):
    for k in ["f_platform","f_media","f_env","f_geo","f_cat","f_lang","f_aff","f_gender","f_age","f_hhi"]:
        st.session_state.pop(k,None)
    st.session_state.pop("f_cpm",None)
    st.rerun()

f=df.copy()
def keep(mask):
    global f
    f=f[mask]
if sel_platform: keep(f.Platform.apply(lambda x: bool(set(x)&set(sel_platform))))
if sel_media: keep(f["Media type"].apply(lambda x: bool(set(x)&set(sel_media))))
if sel_env: keep(f.Environment.isin(sel_env))
if sel_geo: keep(f.Geography.apply(lambda x: any(g in x for g in sel_geo)))
if sel_cat and "Content category" in f.columns:
    keep(f["Content category"].isin(sel_cat))
if sel_lang: keep(f.Languages.apply(lambda x: bool(set(x)&set(sel_lang))))
keep(f["Floor CPM (₹)"].between(cpm_range[0],cpm_range[1]))
if sel_aff: keep(f.Affinities.apply(lambda x: bool(set(x)&set(sel_aff))))
if gender=="Female": keep(f["Female %"]>0)
elif gender=="Male": keep(f["Male %"]>0)
if age!="Any": keep(f[f"Age {age} %"]>0)
if hhi!="Any": keep(f[f"HHI {hhi} %"]>0)

c1,c2,c3,c4=st.columns(4)
c1.metric("Matching properties",len(f))
c2.metric("Average CPM",f"₹{f['CPM (₹)'].mean():,.0f}" if len(f) else "—")
c3.metric("Average floor CPM",f"₹{f['Floor CPM (₹)'].mean():,.0f}" if len(f) else "—")
c4.metric("Est. women 25–34 metro reach",f"{f['Est. women 25–34 metro reach'].sum():,.0f}" if len(f) else "—")

st.subheader("Inventory results")
if f.empty:
    st.warning("No properties match all selected filters. Try widening the CPM range, removing one audience filter, or adding more languages/platforms.")
else:
    display_cols=["Property","Type","Platform","Media type","Environment","Content category","Languages","CPM (₹)","Floor CPM (₹)","Monthly users","Est. women 25–34 metro reach","Confidence"]
    sort_col=st.selectbox("Sort results",["CPM (₹)","Floor CPM (₹)","Monthly users","Est. metro users","Est. women 25–34 metro reach","Female %","Age 25–34 %"],index=0)
    sort_dir=st.radio("Order",["Ascending","Descending"],horizontal=True)
    st.dataframe(f.sort_values(sort_col,ascending=sort_dir=="Ascending")[display_cols],use_container_width=True,hide_index=True)
    st.download_button("⬇️ Export current results (CSV)",f.to_csv(index=False).encode("utf-8"),"spendoptix_filtered_inventory.csv","text/csv")
    shortlist_names=st.multiselect("Add properties to shortlist",f.Property.tolist(),key="shortlist_select")
    if shortlist_names:
        shortlist=f[f.Property.isin(shortlist_names)]
        st.download_button("⭐ Download shortlist (CSV)",shortlist.to_csv(index=False).encode("utf-8"),"spendoptix_shortlist.csv","text/csv")
    st.subheader("Property detail")
    chosen=st.selectbox("Select a property",f.Property.tolist())
    d=f[f.Property==chosen].iloc[0]
    a,b,c=st.columns(3); a.metric("Indicative CPM",f"₹{d['CPM (₹)']:.0f}"); b.metric("Estimated floor CPM",f"₹{d['Floor CPM (₹)']:.0f}"); c.metric("Monthly users",f"{d['Monthly users']:,}")
    st.write({k:(", ".join(v) if isinstance(v,list) else v) for k,v in d.items() if k not in ["Property"]})
    st.caption("Method: floor CPM = 70% of supplied CPM. Metro share is a type/category heuristic. Audience composition is assigned by broad content-category priors with small property-specific adjustments. Confidence is Low because no publisher-level audience cross-tabs were supplied.")

st.divider(); st.subheader("Campaign budget & reach estimator")
x,y=st.columns(2)
budget=x.number_input("Budget (₹)",min_value=0,step=100000,value=1000000)
chosen_cpm=y.number_input("Planning CPM (₹)",min_value=1.0,step=5.0,value=155.0)
impressions=(budget/chosen_cpm)*1000
st.metric("Estimated impressions",f"{impressions:,.0f}")
st.caption("Formula: budget ÷ CPM × 1,000. This is gross impression math, not unique reach or a delivery forecast.")

st.divider(); st.subheader("Test brief")
st.markdown("**Reach women aged 25–34 in metros, Hindi and English, on premium video, under ₹250 CPM.**")
test=df[(df["Female %"]>0)&(df["Age 25–34 %"]>0)&(df["Metro share %"]>0)&(df.Languages.apply(lambda x: bool(set(x)&{'Hindi','English'})))&(df["Media type"].apply(lambda x:'Video' in x))&(df["CPM (₹)"]<250)]
# For this brief, premium video is interpreted as OTT/CTV video, excluding web display.
test=test[test.Environment.isin(["OTT","CTV"])]
st.write(f"**{len(test)} matching properties** under the stated rule. The table below is a directional shortlist; the estimated women 25–34 metro reach is not a verified audience count.")
if len(test):
    test=test.sort_values("Est. women 25–34 metro reach",ascending=False)
    st.dataframe(test[["Property","Environment","Languages","CPM (₹)","Floor CPM (₹)","Est. women 25–34 metro reach","Confidence"]],use_container_width=True,hide_index=True)
    st.markdown("**Why these are relevant:** they meet the modeled language, video environment, CPM and broad audience filters. Prioritize larger modeled metro audience first, then validate publisher targeting availability, inventory, frequency and actual audience overlap before booking.")

with st.expander("Data quality & assumptions"):
    st.markdown("""
    - **Input:** the 30 supplied rows are preserved in `inventory.csv`.
    - **Normalization:** Aaj Tak OTT naming is normalized to Aaj Tak; `Jiotv+` is normalized to JioTV+; OTT and CTV versions remain separate inventory records. Aajtak.in remains a separate web property.
    - **No fabricated App row:** the source data contains OTT, CTV and Web types only. Android/iOS are inferred as potential OTT app platforms, not a new source inventory record.
    - **CPM outlier review:** SAMSUNG TV PLUS (₹330), Plex (₹265), and Sun NXT (₹245) are visible at their supplied CPMs. Values are not silently altered; validate with seller rate cards.
    - **Floor CPM:** estimated at 70% of supplied CPM as an explicit planning assumption, never above supplied CPM. It is not an observed negotiated floor.
    - **Audience data:** gender, age, income, affinities, metro share and reach are heuristic estimates, Low confidence. They are not sourced publisher data.
    - **Reach limitation:** estimated women 25–34 metro reach multiplies separate marginal shares as a directional proxy. It assumes independence; actual joint audience overlap may differ materially.
    - **Language/category mapping:** inferred from property name and broad known positioning; validate with publisher media kits.
    - **Duplicates:** repeated brand names across OTT and CTV remain separate because they represent different environments. Raw monthly users must not be summed as deduplicated unique people.
    """)

st.caption("Prototype prepared for the SpendOptix Product Owner exercise • AI-assisted implementation; estimates and mappings require human validation.")
