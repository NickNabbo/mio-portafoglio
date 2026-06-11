import streamlit as st
import pandas as pd
import glob

# Configurazione della pagina
st.set_page_config(page_title="Portafoglio Completo", layout="wide")
st.title("📊 Il Mio Portafoglio Completo")

# Funzione per leggere i CSV
@st.cache_data(ttl=60)
def carica_tutti_i_file():
    tutti_i_dati = []
    file_csv = glob.glob("*.csv")
    
    for file in file_csv:
        try:
            nome_categoria = file.replace("tmp556F.xlsx - ", "").replace(".csv", "")
            # sep=None aiuta a leggere sia i file con la virgola che col punto e virgola
            df = pd.read_csv(file, sep=None, engine='python', on_bad_lines='skip')
            
            if 'Denominazione' in df.columns:
                df = df.dropna(subset=['Denominazione'])
                df['Categoria_File'] = nome_categoria
                tutti_i_dati.append(df)
        except Exception:
            pass
            
    if tutti_i_dati:
        return pd.concat(tutti_i_dati, ignore_index=True)
    return pd.DataFrame()

df_completo = carica_tutti_i_file()

# Interfaccia
if df_completo.empty:
    st.warning("Nessun dato trovato. Assicurati di aver caricato i file .csv su GitHub!")
else:
    st.success(f"Trovati {len(df_completo)} titoli nei tuoi file!")
    
    colonne_base = ['Denominazione', 'Ultimo', 'Var.%']
    if 'Isin' in df_completo.columns:
        colonne_base.append('Isin')
    
    categorie_trovate = df_completo['Categoria_File'].unique()
    tabs = st.tabs(list(categorie_trovate))
    
    def evidenzia_variazione(val):
        try:
            if float(val) > 0: return 'color: green'
            elif float(val) < 0: return 'color: red'
        except: pass
        return ''

    for i, categoria in enumerate(categorie_trovate):
        with tabs[i]:
            df_filtrato = df_completo[df_completo['Categoria_File'] == categoria]
            colonne_finali = [col for col in colonne_base if col in df_filtrato.columns]
            
            if 'Var.%' in colonne_finali:
                st.dataframe(df_filtrato[colonne_finali].style.map(evidenzia_variazione, subset=['Var.%']), use_container_width=True, hide_index=True)
            else:
                st.dataframe(df_filtrato[colonne_finali], use_container_width=True, hide_index=True)

st.write("---")
# Il parametro key risolve l'errore DuplicateElementId
if st.button("Ricarica Dati Ora", key="bottone_unico_aggiornamento"):
    st.cache_data.clear()
    st.rerun()
