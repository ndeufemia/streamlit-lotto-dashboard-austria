import streamlit as st
import pandas as pd
import numpy as np
import requests
import re
import io
from urllib.parse import urljoin
import matplotlib.pyplot as plt
import seaborn as sns
from datetime import datetime

# --- Seiten-Konfiguration ---
st.set_page_config(page_title="Österreichisches Lotto Dashboard", page_icon="🍀", layout="wide")

# --- Datenlade-Logik ---
@st.cache_data(show_spinner=False)
def load_lotto_data():
    base_url = "https://www.win2day.at/lotterie/lotto/lotto-statistik-zahlen-ergebnisse-download"
    headers = {'User-Agent': 'Mozilla/5.0'}
    
    try:
        response = requests.get(base_url, headers=headers)
        response.raise_for_status()
        
        links = set(re.findall(r'href="([^"]+\.csv[^"]*)"', response.text, re.IGNORECASE))
        csv_urls = [urljoin("https://www.win2day.at", link.replace('&amp;', '&')) for link in links if 'Lotto' in link]
        
        all_data = []
        for url in csv_urls:
            try:
                year_match = re.search(r'Lotto_(\d{4})', url)
                year = int(year_match.group(1)) if year_match else None
                
                res = requests.get(url, headers=headers)
                text = res.text
                if text.startswith('\ufeff'):
                    text = text[1:]
                
                df = pd.read_csv(io.StringIO(text), sep=';', on_bad_lines='skip')
                
                if 'Zahl1' in df.columns and year:
                    df['Jahr'] = year
                    all_data.append(df)
            except Exception:
                continue
                
        if not all_data:
            return None
            
        combined_df = pd.concat(all_data, ignore_index=True)
        combined_df = combined_df.dropna(subset=['Zahl1', 'Datum']).copy()
        
        combined_df['Tag'] = combined_df['Datum'].astype(str).str.split('.').str[0].apply(pd.to_numeric, errors='coerce')
        combined_df['Monat'] = combined_df['Datum'].astype(str).str.split('.').str[1].apply(pd.to_numeric, errors='coerce')
        combined_df = combined_df.dropna(subset=['Jahr', 'Monat', 'Tag'])
        
        combined_df['Datum_Full'] = pd.to_datetime(
            combined_df[['Jahr', 'Monat', 'Tag']].rename(columns={'Jahr': 'year', 'Monat': 'month', 'Tag': 'day'}), 
            errors='coerce'
        )
        
        cols = ['Zahl1', 'Zahl2', 'Zahl3', 'Zahl4', 'Zahl5', 'Zahl6']
        for c in cols:
            combined_df[c] = pd.to_numeric(combined_df[c], errors='coerce').astype('Int64')
        combined_df['Zusatzzahl'] = pd.to_numeric(combined_df['Zusatzzahl'], errors='coerce').astype('Int64')
        
        combined_df = combined_df.dropna(subset=cols + ['Datum_Full']).sort_values('Datum_Full', ascending=False)
        for c in cols + ['Zusatzzahl', 'Jahr', 'Monat', 'Tag']:
            combined_df[c] = combined_df[c].astype(int)
            
        combined_df['Summe'] = combined_df[cols].sum(axis=1).astype(int)
        
        return combined_df
    except Exception as e:
        st.error(f"Fehler beim Laden der Daten: {e}")
        return None

# --- Dashboard Start ---
st.title("🍀 Lotto Analyse & Generator (6 aus 45)")

with st.spinner("Lade und verarbeite historische Lotto-Daten..."):
    df_raw = load_lotto_data()

if df_raw is not None:
    # --- Sidebar ---
    st.sidebar.header("⚙️ Auswertungs-Filter")
    
    jahre = ["Alle"] + sorted(df_raw['Jahr'].unique().tolist(), reverse=True)
    monate = ["Alle", "1 (Jan)", "2 (Feb)", "3 (Mär)", "4 (Apr)", "5 (Mai)", "6 (Jun)", "7 (Jul)", "8 (Aug)", "9 (Sep)", "10 (Okt)", "11 (Nov)", "12 (Dez)"]
    
    selected_jahr = st.sidebar.selectbox("Jahr", jahre)
    selected_monat_str = st.sidebar.selectbox("Monat", monate)
    
    df = df_raw.copy()
    if selected_jahr != "Alle":
        df = df[df['Jahr'] == int(selected_jahr)]
    if selected_monat_str != "Alle":
        m_int = int(selected_monat_str.split(" ")[0])
        df = df[df['Monat'] == m_int]
        
    st.sidebar.success(f"{len(df)} Ziehungen im Zeitraum gefunden.")
    
    if st.sidebar.button("🔄 Neueste Daten vom Server laden"):
        load_lotto_data.clear()
        st.rerun()

    if len(df) == 0:
        st.warning("Für diesen Zeitraum liegen keine Daten vor.")
        st.stop()

    cols = ['Zahl1', 'Zahl2', 'Zahl3', 'Zahl4', 'Zahl5', 'Zahl6']
    all_nums = df[cols].values.flatten()
    
    num_counts = pd.Series(all_nums).value_counts().sort_index()
    num_counts.index = num_counts.index.astype(int)
    
    zz_counts = df['Zusatzzahl'].value_counts().sort_index()
    zz_counts.index = zz_counts.index.astype(int)

    # --- Tabs ---
    tab1, tab2, tab3, tab4, tab5, tab6 = st.tabs([
        "📊 Häufigkeiten", 
        "🔗 Muster", 
        "📈 Erweiterte Analysen", 
        "📅 Ziehungshistorie", 
        "🎰 Generator",
        "🎯 Tipp-Prüfer"
    ])

    # --- TAB 1: Häufigkeiten ---
    with tab1:
        st.subheader("Häufigkeitsverteilung der Hauptzahlen")
        full_index = pd.Index(range(1, 46), dtype=int)
        
        sort_main = st.radio("Diagramm sortieren nach:", ["Zahl (1-45)", "Häufigkeit (Absteigend)"], key="sort_main", horizontal=True)
        
        chart_data_nums = num_counts.reindex(full_index, fill_value=0).astype(int)
        if sort_main == "Häufigkeit (Absteigend)":
            chart_data_nums = chart_data_nums.sort_values(ascending=False)
            
        # Fix: Verwende Matplotlib damit die Sortierung des Charts erzwungen wird
        fig_m, ax_m = plt.subplots(figsize=(12, 5))
        ax_m.bar(chart_data_nums.index.astype(str), chart_data_nums.values, color="#3b82f6")
        ax_m.set_xlabel("Lottozahl")
        ax_m.set_ylabel("Häufigkeit")
        plt.xticks(rotation=0 if sort_main == "Zahl (1-45)" else 90)
        st.pyplot(fig_m)
        
        with st.expander("Tabelle anzeigen (Klick auf Spaltenkopf zum Sortieren)"):
            df_freq = chart_data_nums.reset_index()
            df_freq.columns = ['Lottozahl', 'Ziehungen']
            st.dataframe(df_freq, hide_index=True, use_container_width=True)

        st.divider()

        st.subheader("Häufigkeitsverteilung der Zusatzzahlen")
        
        sort_zz = st.radio("Diagramm sortieren nach:", ["Zusatzzahl (1-45)", "Häufigkeit (Absteigend)"], key="sort_zz", horizontal=True)
        
        chart_data_zz = zz_counts.reindex(full_index, fill_value=0).astype(int)
        if sort_zz == "Häufigkeit (Absteigend)":
            chart_data_zz = chart_data_zz.sort_values(ascending=False)
            
        fig_z, ax_z = plt.subplots(figsize=(12, 5))
        ax_z.bar(chart_data_zz.index.astype(str), chart_data_zz.values, color="#ef4444")
        ax_z.set_xlabel("Zusatzzahl")
        ax_z.set_ylabel("Häufigkeit")
        plt.xticks(rotation=0 if sort_zz == "Zusatzzahl (1-45)" else 90)
        st.pyplot(fig_z)
        
        with st.expander("Tabelle anzeigen (Klick auf Spaltenkopf zum Sortieren)"):
            df_zz_freq = chart_data_zz.reset_index()
            df_zz_freq.columns = ['Zusatzzahl', 'Ziehungen']
            st.dataframe(df_zz_freq, hide_index=True, use_container_width=True)

    # --- TAB 2: Muster & Paare ---
    with tab2:
        st.subheader("Heatmap: Gemeinsame Ziehungen (Paare)")
        if len(df) > 10:
            pair_counts = np.zeros((46, 46), dtype=int)
            for _, row in df[cols].iterrows():
                nums = sorted([int(x) for x in row.values])
                for i in range(len(nums)):
                    for j in range(i+1, len(nums)):
                        pair_counts[nums[i], nums[j]] += 1
                        pair_counts[nums[j], nums[i]] += 1
            
            fig, ax = plt.subplots(figsize=(10, 8))
            sns.heatmap(pair_counts[1:, 1:], cmap="YlGnBu", ax=ax, xticklabels=5, yticklabels=5, fmt="d")
            ax.set_xticks(np.arange(0, 45, 5) + 0.5)
            ax.set_xticklabels(np.arange(1, 46, 5))
            ax.set_yticks(np.arange(0, 45, 5) + 0.5)
            ax.set_yticklabels(np.arange(1, 46, 5))
            st.pyplot(fig)
            
            pairs_flat = [(f"{i} & {j}", int(pair_counts[i, j])) for i in range(1, 46) for j in range(i+1, 46)]
            df_pairs = pd.DataFrame(pairs_flat, columns=['Zahlenpaar', 'Gemeinsame Ziehungen'])
            
            st.write("Detaillierte Auflistung (Klick auf Spaltenkopf zum Sortieren):")
            st.dataframe(df_pairs.sort_values('Gemeinsame Ziehungen', ascending=False), use_container_width=True, hide_index=True)
        else:
            st.info("Zu wenige Daten für eine sinnvolle Muster-Analyse im gewählten Zeitraum.")

    # --- TAB 3: Erweiterte Analysen ---
    with tab3:
        st.subheader("Gerade vs. Ungerade Zahlen")
        evens = int(sum(1 for x in all_nums if x % 2 == 0))
        odds = int(len(all_nums) - evens)
        
        col_pie, col_table = st.columns(2)
        with col_pie:
            fig, ax = plt.subplots(figsize=(4,4))
            ax.pie([evens, odds], labels=['Gerade', 'Ungerade'], autopct='%1.1f%%', colors=['#60a5fa', '#f87171'])
            st.pyplot(fig)
        with col_table:
            st.write("Exakte Zählung:")
            df_even_odd = pd.DataFrame({'Kategorie': ['Gerade', 'Ungerade'], 'Anzahl': [evens, odds]})
            st.dataframe(df_even_odd, hide_index=True, use_container_width=True)
        
        st.divider()

        st.subheader("Verteilung der Zahlensummen")
        fig2, ax2 = plt.subplots(figsize=(10, 4))
        sns.histplot(df['Summe'], bins=20, kde=True, color="purple", ax=ax2)
        st.pyplot(fig2)
        
        with st.expander("Tabelle anzeigen (Klick auf Spaltenkopf zum Sortieren)"):
            df_sum = df['Summe'].value_counts().reset_index()
            df_sum.columns = ['Summen-Wert', 'Anzahl Ziehungen']
            st.dataframe(df_sum.sort_values('Summen-Wert'), hide_index=True, use_container_width=True)

        st.divider()
        st.subheader("⏳ Überfälligkeits-Check (Coldest Numbers)")
        
        last_seen = {}
        for num in range(1, 46):
            mask = df_raw[cols].isin([num]).any(axis=1)
            if mask.any():
                last_date = df_raw[mask]['Datum_Full'].max()
                days_ago = int((datetime.now() - last_date).days)
                last_seen[num] = {"Lottozahl": num, "Letzte Ziehung": last_date.strftime("%d.%m.%Y"), "Tage her": days_ago}
            else:
                last_seen[num] = {"Lottozahl": num, "Letzte Ziehung": "Nie", "Tage her": 9999}
                
        df_last_seen = pd.DataFrame(list(last_seen.values()))
        st.dataframe(df_last_seen.sort_values('Tage her', ascending=False), use_container_width=True, hide_index=True)

    # --- TAB 4: Ziehungshistorie & Suche ---
    with tab4:
        st.subheader("📅 Alle Ziehungen durchsuchen")
        
        col_date1, col_date2 = st.columns(2)
        with col_date1:
            start_date = st.date_input("Von Datum", df_raw['Datum_Full'].min().date())
        with col_date2:
            end_date = st.date_input("Bis Datum", df_raw['Datum_Full'].max().date())
            
        mask = (df_raw['Datum_Full'].dt.date >= start_date) & (df_raw['Datum_Full'].dt.date <= end_date)
        df_history = df_raw[mask].copy()
        
        df_history['Datum'] = df_history['Datum_Full'].dt.strftime('%d.%m.%Y')
        display_cols = ['Datum', 'Zahl1', 'Zahl2', 'Zahl3', 'Zahl4', 'Zahl5', 'Zahl6', 'Zusatzzahl', 'Summe']
        
        st.write(f"Zeige {len(df_history)} Ziehungen:")
        st.dataframe(df_history[display_cols].reset_index(drop=True), use_container_width=True)

    # --- TAB 5: Zahlen-Generator ---
    with tab5:
        st.subheader("🔮 KI-Generator")
        
        weights = num_counts.reindex(full_index, fill_value=0.1).values
        weights = weights / weights.sum()
        
        zz_w = zz_counts.reindex(full_index, fill_value=0.1).values
        zz_w = zz_w / zz_w.sum()

        target_date = st.date_input("Für welches Ziehungsdatum willst du Zahlen generieren?")
        
        if st.button("Tipp generieren 🎰", type="primary"):
            seed = int(datetime.combine(target_date, datetime.min.time()).timestamp())
            np.random.seed(seed)
            
            drawn_nums = np.random.choice(np.arange(1, 46), size=6, replace=False, p=weights)
            drawn_nums.sort()
            
            zz = np.random.choice(np.arange(1, 46), size=1, p=zz_w)[0]
            while zz in drawn_nums:
                zz = np.random.choice(np.arange(1, 46), size=1, p=zz_w)[0]
            
            col_res1, col_res2 = st.columns(2)
            with col_res1:
                st.metric("Dein Tipp (Hauptzahlen)", ", ".join(map(str, drawn_nums.astype(int))))
            with col_res2:
                st.metric("Zusatzzahl", str(int(zz)))
            st.balloons()

   # --- TAB 6: Tipp-Prüfer & Optimierer ---
    with tab6:
        st.subheader("🎯 Tipp-Prüfer & Matrix")
        
        # Initialisierung
        if 'selected_numbers' not in st.session_state: st.session_state.selected_numbers = set()
        if 'opt_numbers' not in st.session_state: st.session_state.opt_numbers = []

        # Tipp-Matrix mit Reset-Button
        col_reset, col_title = st.columns([1, 6])
        if col_reset.button("🗑️ Reset", use_container_width=True):
            st.session_state.selected_numbers = set()
            st.session_state.opt_numbers = []
            st.rerun()
            
        cols_grid = st.columns(9)
        for i in range(1, 46):
            btn_type = "primary" if i in st.session_state.selected_numbers else "secondary"
            if cols_grid[(i-1) % 9].button(f"{i}", key=f"btn_{i}", use_container_width=True, type=btn_type):
                if i in st.session_state.selected_numbers: st.session_state.selected_numbers.remove(i)
                elif len(st.session_state.selected_numbers) < 6: st.session_state.selected_numbers.add(i)
                st.rerun()

        selected = sorted(list(st.session_state.selected_numbers))
        st.write(f"### Aktueller Tipp: {selected}")
        
        if st.button("🚀 Tipp analysieren"):
            if len(selected) == 6:
                user_nums_set = set(selected)
                
                # 1. Analyse & Einfärbung (Bessere Lesbarkeit: Schwarz auf Grün)
                match_df = df_raw.copy()
                match_df['Treffer'] = match_df[cols].apply(lambda r: len(set(r).intersection(user_nums_set)), axis=1).astype(int)
                match_df = match_df.sort_values(by=['Treffer', 'Datum_Full'], ascending=[False, False]).head(10)
                
                def highlight_hits(row):
                    # Nur auf die cols [Zahl1...Zahl6] anwenden
                    styles = [''] * len(row)
                    for i, col in enumerate(row.index):
                        if col in cols and row[col] in user_nums_set:
                            styles[i] = 'background-color: #22c55e; color: #000000; font-weight: bold;'
                    return styles

                display_df = match_df[['Treffer', 'Datum', *cols, 'Zusatzzahl']]
                st.dataframe(display_df.style.apply(highlight_hits, axis=1), use_container_width=True)
                
                # 2. Optimierungsvorschlag (Fix: Ersetzt exakt die fehlenden Zahlen)
                user_freq = {num: num_counts.get(num, 0) for num in selected}
                coldest = [k for k, v in sorted(user_freq.items(), key=lambda x: x[1])][:2]
                hot = [n for n in num_counts.sort_values(ascending=False).index if n not in selected][:2]
                
                # Sicherstellen, dass wir 6 Zahlen haben
                st.session_state.opt_numbers = sorted([n for n in selected if n not in coldest] + hot)

            else: st.warning("Wähle genau 6 Zahlen!")

        # Button zum Übernehmen des Optimierungsvorschlags
        if st.session_state.opt_numbers:
            st.success(f"Optimierter Vorschlag: {st.session_state.opt_numbers}")
            if st.button("💡 Optimierten Tipp übernehmen"):
                st.session_state.selected_numbers = set(st.session_state.opt_numbers)
                st.session_state.opt_numbers = [] # Reset nach Übernahme
                st.rerun()
# --- Footer der Sidebar ---
with st.sidebar:
    st.markdown("---") # Trennlinie
    st.markdown(
        """
        <div style="position: absolute; bottom: 20px; width: 100%; text-align: center;">
            <p style="font-size: 12px; color: #888;">
                Made with 🍀 by <br>
                <a href="https://www.linkedin.com/in/ndeufemia/" style="text-decoration: none; color: #3b82f6; font-weight: bold;">
                    Nico Deufemia
                </a>
            </p>
        </div>
        """,
        unsafe_allow_html=True
    )
