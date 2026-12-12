from pathlib import Path
import streamlit as st
from search import load_codes, search

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data/processed/icd10.csv"

st.set_page_config(page_title="Clinical Coding Assistant · ICD-10", page_icon="🩺", layout="centered")
st.title("Clinical Coding Assistant")
st.caption("Lokal prototype · ICD-10 · Ortopedi")
st.warning("Beslutningsstøtte: Forslagene er ikke en diagnose eller fasit. Kontroller alltid kode, kodeveiledning og dokumentasjon før klinisk bruk. Ikke lim inn pasientopplysninger.")

if not DATA.exists():
    st.info("Ingen kodefil er importert ennå. Se README for å hente den offisielle norske ICD-10-listen og importere den lokalt.")
    st.stop()

codes = load_codes(DATA)
st.caption(f"Lokalt kodegrunnlag: {len(codes):,} koder · kilde/år føres i importnotatet")
query = st.text_area("Beskrivelse eller søkeord", height=130, placeholder="Syntetisk eksempel: smerter i kne etter gammelt brudd")
limit = st.slider("Antall forslag", min_value=3, max_value=10, value=5)
if st.button("Søk", type="primary"):
    if not query.strip():
        st.warning("Skriv inn noen søkeord.")
    else:
        st.caption("Bruk kun syntetiske beskrivelser i denne prototypen.")
        results = search(query, codes, limit)
        if not results:
            st.info("Ingen treff. Prøv andre ord eller søk direkte på kode.")
        for item, score, matched in results:
            with st.container(border=True):
                st.markdown(f"**{item.code} — {item.title}**")
                if item.extra:
                    st.caption(item.extra)
                st.caption(f"Tekstlig treffscore: {score} · treff på: {', '.join(matched)}")
                st.caption("Kontroller alltid om kode og underkategori passer til dokumentasjonen.")
