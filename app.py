import streamlit as st
import pandas as pd
import glob

# Configurazione della pagina per il cellulare
st.set_page_config(page_title="Portafoglio Completo", layout="wide")
st.title("📊 Il Mio Portafoglio Completo")

# --- FUNZIONE CHE LEGGE TUTTI I TUOI FILE IN AUTOMATICO ---
@st.cache_data(ttl=60)
def carica_tutti_i_file():
    tutti_i_dati = []
    # Cerca tutti i file che finiscono con .csv nella cartella
    file_csv = glob.glob("*.csv")
    
    for file in file_csv:
        try:
            # Ricava il nome della categoria direttamente dal nome del tuo file Excel/CSV
            # Es: da "tmp556F.xlsx - Azioni ita 200.csv" diventa "Azioni ita 200"
            nome_categoria = file.replace("tmp556F.xlsx - ", "").replace(".csv", "")
            
            # Legge il file
            df = pd.read_csv(file, encoding='latin-1', sep=',', on_bad_lines='skip')
            
            # Controlla se il file contiene la colonna 'Denominazione' (ignora file vuoti)
            if 'Denominazione' in df.columns:
                df = df.dropna(subset=['Denominazione']) # Toglie le righe vuote
                df['Categoria_File'] = nome_categoria
                tutti_i_dati.append(df)
        except Exception as e:
            pass
            
    # Unisce tutti i file in un'unica grande tabella
    if tutti_i_dati:
        return pd.concat(tutti_i_dati, ignore_index=True)
    return pd.DataFrame()

# Avvia la lettura
df_completo = carica_tutti_i_file()

# --- VISUALIZZAZIONE SULL'APP ---
if df_completo.empty:
    st.warning("Nessun dato trovato. Assicurati di aver caricato i file .csv su GitHub!")
else:
    st.success(f"Trovati {len(df_completo)} titoli nei tuoi file!")
    
    # Colonne principali che vogliamo mostrare (se esistono nei tuoi file)
    colonne_base = ['Denominazione', 'Ultimo', 'Var.%']
    if 'Isin' in df_completo.columns:
        colonne_base.append('Isin')
    if 'Mercato' in df_completo.columns:
        colonne_base.append('Mercato')

    # Crea automaticamente le schede (Tabs) in base ai nomi dei tuoi file
    categorie_trovate = df_completo['Categoria_File'].unique()
    tabs = st.tabs(list(categorie_trovate))
    
    # Funzione per colorare le variazioni di verde o rosso
    def evidenzia_variazione(val):
        try:
            if float(val) > 0: return 'color: green'
            elif float(val) < 0: return 'color: red'
        except: pass
        return ''

    # Riempie ogni scheda con i suoi titoli
    for i, categoria in enumerate(categorie_trovate):
        with tabs[i]:
            df_filtrato = df_completo[df_completo['Categoria_File'] == categoria]
            
            # Prende solo le colonne che effettivamente esistono in quel file specifico
            colonne_finali = [col for col in colonne_base if col in df_filtrato.columns]
            
            # Mostra la tabella
            if 'Var.%' in colonne_finali:
                st.dataframe(df_filtrato[colonne_finali].style.map(evidenzia_variazione, subset=['Var.%']), use_container_width=True, hide_index=True)
            else:
                st.dataframe(df_filtrato[colonne_finali], use_container_width=True, hide_index=True)

if st.button("Ricarica Dati"):
    st.cache_data.clear()
    st.rerun()
if st.button("Ricarica Dati"):
    st.cache_data.clear()
    st.rerun()
