
import io
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import streamlit as st

st.set_page_config(page_title="Fault & Channel Orientation Analyzer", layout="wide")
st.title("Fault & Channel Orientation Analyzer")
st.caption("Rose diagrams and Monte Carlo Rayleigh uniformity tests for geological orientations")

def statistics(values, axial, reps=20000, seed=42):
    a=np.asarray(values,dtype=float)
    a=a[np.isfinite(a)]
    if len(a)<3: raise ValueError("At least 3 valid orientations are required")
    period=180 if axial else 360
    a=a%period
    t=np.deg2rad(a*(2 if axial else 1))
    x,y=np.cos(t).mean(),np.sin(t).mean()
    R=float(np.hypot(x,y))
    mean=float((np.rad2deg(np.arctan2(y,x))%360)/(2 if axial else 1))
    rng=np.random.default_rng(seed)
    exceed=0
    for start in range(0,reps,1000):
        k=min(1000,reps-start)
        u=rng.uniform(0,2*np.pi,size=(k,len(a)))
        simulated=np.hypot(np.cos(u).sum(axis=1),np.sin(u).sum(axis=1))/len(a)
        exceed+=int(np.sum(simulated>=R-1e-12))
    return dict(n=len(a),mean=mean,R=R,Z=len(a)*R**2,p=(exceed+1)/(reps+1),angles=a)

def plot_rose(angles,axial,bin_size,name,color):
    period=180 if axial else 360
    edges=np.arange(0,period,bin_size,dtype=float)
    edges=np.r_[edges,period]
    counts,_=np.histogram(angles,bins=edges)
    centers=np.deg2rad((edges[1:]+edges[:-1])/2)
    widths=np.deg2rad(np.diff(edges))
    if axial:
        centers=np.r_[centers,centers+np.pi]
        widths=np.r_[widths,widths]
        counts=np.r_[counts,counts]
    fig,ax=plt.subplots(figsize=(6,6),subplot_kw={"projection":"polar"})
    ax.bar(centers,counts,width=widths*.96,color=color,edgecolor="white",alpha=.85)
    ax.set_theta_zero_location("N")
    ax.set_theta_direction(-1)
    ax.set_title(name,pad=20)
    fig.tight_layout()
    return fig

with st.sidebar:
    st.header("Settings")
    axial=st.radio("Orientation type",["Axial (0–180°)","Directional (0–360°)"])=="Axial (0–180°)"
    bin_size=st.select_slider("Bin size (degrees)",[5,10,15,20,30],value=10)
    reps=st.select_slider("Monte Carlo simulations",[5000,20000,50000,100000],value=20000)
    alpha=st.number_input("Significance level",0.001,0.2,0.05,step=0.01)
    seed=st.number_input("Random seed",0,1000000,42)

st.info("For fault strikes and undirected channel axes, choose **Axial**. Rayleigh tests preferred orientation against uniformity, not whether faults control channels.")
mode=st.radio("Input",["Manual","CSV upload"],horizontal=True)
datasets={}
if mode=="Manual":
    c1,c2=st.columns(2)
    with c1: f=st.text_area("Fault azimuths","5, 8, 12, 15, 178, 2, 10, 6, 14, 175")
    with c2: c=st.text_area("Channel azimuths","12, 18, 25, 20, 8, 16, 30, 10, 22, 15")
    try:
        datasets={"Fault":[float(v.strip().replace("°","")) for v in f.replace("\n",",").replace(";",",").split(",") if v.strip()],
                  "Channel":[float(v.strip().replace("°","")) for v in c.replace("\n",",").replace(";",",").split(",") if v.strip()]}
    except ValueError: st.error("Please enter numeric azimuths separated by commas or new lines.")
else:
    uploaded=st.file_uploader("Upload a CSV containing numeric azimuth columns",type="csv")
    if uploaded:
        df=pd.read_csv(uploaded)
        numeric=df.select_dtypes(include="number").columns.tolist()
        if numeric:
            c1,c2=st.columns(2)
            with c1: fc=st.selectbox("Fault column",["(none)"]+numeric,index=1)
            with c2: cc=st.selectbox("Channel column",["(none)"]+numeric,index=min(2,len(numeric)))
            if fc!="(none)": datasets["Fault"]=df[fc].dropna().tolist()
            if cc!="(none)": datasets["Channel"]=df[cc].dropna().tolist()
        else: st.warning("No numeric columns found.")

results={}
for col,(name,values) in zip(st.columns(2),datasets.items()):
    with col:
        st.subheader(name)
        try:
            r=statistics(values,axial,reps,seed)
            results[name]=r
            fig=plot_rose(r["angles"],axial,bin_size,name,"#2455a4" if name=="Fault" else "#dc8731")
            st.pyplot(fig)
            b=io.BytesIO()
            fig.savefig(b,format="png",dpi=200,bbox_inches="tight")
            st.download_button("Download rose diagram PNG",b.getvalue(),file_name=f"{name.lower()}_rose.png",mime="image/png")
            plt.close(fig)
            st.metric("Mean orientation",f'{r["mean"]:.1f}°')
            st.metric("Mean resultant length R",f'{r["R"]:.3f}')
            st.metric("Rayleigh Monte Carlo p-value",f'{r["p"]:.5f}')
            st.write("**Significant preferred orientation**" if r["p"]<alpha else "**Not enough evidence against uniformity**")
            st.caption(f'n={r["n"]}; Z=nR²={r["Z"]:.3f}; p estimated from {reps:,} null simulations (seed={seed}).')
        except ValueError as e: st.warning(str(e))

if results:
    rows=[{"Dataset":name,"n":r["n"],"Mean axis (degrees)":r["mean"],"R":r["R"],"Z":r["Z"],"Monte Carlo p":r["p"],"Significant":r["p"]<alpha} for name,r in results.items()]
    st.dataframe(pd.DataFrame(rows),hide_index=True)
    st.download_button("Download statistics CSV",pd.DataFrame(rows).to_csv(index=False).encode(),file_name="orientation_results.csv",mime="text/csv")
    if "Fault" in results and "Channel" in results:
        diff=abs(results["Fault"]["mean"]-results["Channel"]["mean"])
        diff=min(diff,(180 if axial else 360)-diff)
        st.write(f"Descriptive global mean-orientation difference: **{diff:.1f}°**")
        st.caption("This difference is descriptive, not a statistical test of fault–channel dependence.")

with st.expander("Scientific interpretation and limitations"):
    st.markdown("""
- **Axial data:** 10° and 190° are equivalent. The app doubles angles for analysis, then halves the reported mean.
- **Rayleigh test:** Null hypothesis is uniformity of orientations. The p-value is estimated using independent uniform random angles; it is reproducible using the seed.
- **Multimodal data:** Two strong modes can cancel, causing Rayleigh to miss structure. Inspect the rose plot.
- **Sampling:** Polyline segments may be spatially dependent. Do not treat densely digitized vertices as independent observations without justification.
- **Structural control:** Similar rose diagrams or significant Rayleigh results alone cannot establish fault control over channels. Consider timing and spatial/geological evidence.
- **Coordinates:** Calculate azimuths using projected map coordinates and geographic/map north, not raw inline/crossline indices.
""")
