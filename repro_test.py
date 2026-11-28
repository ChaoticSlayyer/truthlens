import streamlit as st
import streamlit.components.v1 as components

st.set_page_config(page_title="Repro", layout="wide")

CSS = """
<style>
a.tl-jump-btn {
    cursor: pointer;
    display: flex;
    align-items: center;
    justify-content: center;
    min-height: 2.45rem;
    padding: 0.45rem 0.85rem;
    border-radius: 10px;
    background: rgba(16, 185, 129, 0.1);
    border: 1px solid rgba(16, 185, 129, 0.32);
    color: #34d399 !important;
}
div[data-testid="stIFrame"] {
    height: 0 !important;
    min-height: 0 !important;
    margin: 0 !important;
    overflow: hidden;
    border: 0;
}
#tl-debunk-card { scroll-margin-top: 1.25rem; }
</style>
"""
st.markdown(CSS, unsafe_allow_html=True)
st.title("Repro")

if st.button("Run Analysis"):
    st.session_state["done"] = True

# bridge like real app (enter-to-run + results bridge)
components.html("<script>window.parent.console.log('enter bridge')</script>", height=0)

if st.session_state.get("done"):
    st.markdown('<div id="tl-results-anchor"></div>', unsafe_allow_html=True)
    c1, c2 = st.columns([1.8, 1.4])
    with c1:
        st.markdown("### Executive Forensic Briefing")
    with c2:
        a1, a2 = st.columns(2)
        with a1:
            st.download_button("Dossier (PDF)", data=b"%PDF-fake", file_name="x.pdf", mime="application/pdf", use_container_width=True)
        with a2:
            st.markdown('<a class="tl-jump-btn" href="#tl-debunk-card" data-tl-scroll-target="tl-debunk-card">Scroll to Debunk Card</a>', unsafe_allow_html=True)
    st.write("some results content " * 50)
    st.markdown("---")
    st.markdown('<div id="tl-debunk-card"></div>', unsafe_allow_html=True)
    st.markdown("#### Debunk Card Here")
    st.code("debunk text")
    # results bridge at end, like real app
    bridge = """
    <script>
    (function(){
      function getDoc(){ try{return window.parent.document;}catch(e){return null;} }
      function jumpTo(el){ if(el && el.scrollIntoView) el.scrollIntoView({behavior:"smooth", block:"start"}); }
      function bind(){
        var doc=getDoc(); if(!doc) return;
        doc.querySelectorAll("[data-tl-scroll-target]").forEach(function(link){
          if(link.dataset.tlBound==="1") return; link.dataset.tlBound="1";
          link.addEventListener("click", function(ev){ ev.preventDefault(); jumpTo(doc.getElementById(link.dataset.tlScrollTarget)); });
        });
      }
      bind(); window.setInterval(bind,350);
    })();
    </script>
    """
    components.html(bridge, height=1)
