import streamlit as st
import pandas as pd
import yfinance as yf

# Configurazione della pagina per adattarsi al cellulare
st.set_page_config(page_title="Portafoglio Live", layout="wide")
st.title("📊 Il Mio Portafoglio")

# --- 1. INSERISCI QUI I TUOI TITOLI ---
# Formato: "Nome che vuoi vedere": ["Simbolo", "Categoria"]
# Per Azioni e ETF usa i simboli di Yahoo Finance (es. RACE.MI per l'Italia)
# Per Bond e Certificati per ora mettiamo l'ISIN (aggiungeremo lo scraping dopo)
titoli = {
    "Ferrari": ["RACE.MI", "Azioni"],
    "Stellantis": ["STLAM.MI", "Azioni"],
    "Ishares Core Msci World": ["IWDA.AS", "ETF"],
    "Xtrackers Art Intel": ["XAIX.DE", "ETF"],
    "Btp Tf 4.75% St28": ["IT0005387201", "Titoli di Stato"],
    "Unicredit Spa Mc Oct33": ["IT0005567273", "Obbligazioni"],
    "Bpa Cc Msft/Nvda/Tsla": ["NLBNPIT2WB36", "Certificati"]
}

# --- 2. FUNZIONE PER SCARICARE I PREZZI ---
@st.cache_data(ttl=60) # Aggiorna i dati ogni 60 secondi
def aggiorna_dati():
    risultati = []
    for nome, info in titoli.items():
        simbolo = info[0]
        categoria = info[1]
        
        prezzo = "N/D"
        var = "0.00"
        
        if categoria in ["Azioni", "ETF"]:
            try:
                stock = yf.Ticker(simbolo)
                dati = stock.history(period="1d")
                if not dati.empty:
                    prezzo = round(dati['Close'].iloc[-1], 2)
                    apertura = dati['Open'].iloc[-1]
                    var = round(((prezzo - apertura) / apertura) * 100, 2)
            except Exception:
                pass
        else:
            # Segnaposto per Certificati e Bond (implementeremo lo scraping web in seguito)
            prezzo = "In fase di sviluppo"
            var = "0.00"
            
        risultati.append({"Titolo": nome, "Ultimo Prezzo": prezzo, "Var %": var, "Categoria": categoria})
        
    return pd.DataFrame(risultati)

# --- 3. CARICAMENTO E VISUALIZZAZIONE DATI ---
df = aggiorna_dati()

# Creazione delle schede (Tabs) per navigare facilmente sul telefono
tab_azioni, tab_etf, tab_bond, tab_stato, tab_cert = st.tabs(["Azioni", "ETF", "Obbligazioni", "BTP", "Certificati"])

def evidenzia_var(val):
    try:
        if float(val) > 0: return 'color: green'
        elif float(val) < 0: return 'color: red'
    except: pass
    return ''

# Tab Azioni
with tab_azioni:
    st.dataframe(df[df['Categoria'] == 'Azioni'].style.map(evidenzia_var, subset=['Var %']), use_container_width=True, hide_index=True)

# Tab ETF
with tab_etf:
    st.dataframe(df[df['Categoria'] == 'ETF'].style.map(evidenzia_var, subset=['Var %']), use_container_width=True, hide_index=True)

# Tab Obbligazioni
with tab_bond:
    st.dataframe(df[df['Categoria'] == 'Obbligazioni'].style.map(evidenzia_var, subset=['Var %']), use_container_width=True, hide_index=True)

# Tab Titoli di Stato
with tab_stato:
    st.dataframe(df[df['Categoria'] == 'Titoli di Stato'].style.map(evidenzia_var, subset=['Var %']), use_container_width=True, hide_index=True)

# Tab Certificati
with tab_cert:
    st.dataframe(df[df['Categoria'] == 'Certificati'].style.map(evidenzia_var, subset=['Var %']), use_container_width=True, hide_index=True)

if st.button("Aggiorna Prezzi"):
    st.cache_data.clear()
    st.rerun()
