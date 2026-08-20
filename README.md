# **🍀 Lotto Analyse & Generator (Österreich)**

Ein leistungsstarkes, interaktives Dashboard zur Analyse historischer Ziehungsdaten des österreichischen Lotto "6 aus 45". Dieses Tool bietet detaillierte statistische Auswertungen, Mustererkennung und einen KI-gestützten Tipp-Generator, um statistisch fundierte Lotto-Tipps zu erstellen.

## **📊 Hauptfunktionen**

> * **Live-Datenanbindung:** Automatisches Abrufen der aktuellsten Lotto-Ziehungsdaten direkt von win2day.at.  
> * **Interaktive Statistiken:**  
  * Häufigkeitsverteilung der Hauptzahlen und Zusatzzahlen.  
  * Heatmap zur Erkennung gemeinsamer Zahlenkombinationen (Muster).  
  * Erweiterte Analysen: Gerade/Ungerade-Verhältnis und Summenverteilungen.  
> * **Überfälligkeits-Check:** Identifikation von "kalten" Zahlen, die statistisch gesehen "überfällig" sind.  
> * **KI-Generator:** Erstellt Tipps basierend auf historischen Wahrscheinlichkeiten und Datums-Seeds für reproduzierbare Ergebnisse.  
> * **Tipp-Prüfer & Matrix:**  
  * Intuitive Matrix-Eingabe (ähnlich zum originalen Tippschein).  
  * Historischer Abgleich deines Tipps mit allen bisherigen Ziehungen.  
  * Automatische Tipp-Optimierung durch Austausch statistisch seltener Zahlen gegen "heiße" Zahlen.  
> * **Zeitliche Filter:** Detaillierte Filteroptionen nach Jahren und Monaten für spezifische Auswertungen.

## **🛠 Technische Umsetzung**

> * **Framework:** [Streamlit](https://streamlit.io/) (Python)  
> * **Datenverarbeitung:** Pandas, NumPy  
> * **Visualisierung:** Matplotlib, Seaborn  
> * **Deployment:** Streamlit Community Cloud

## **🚀 Installation & Lokale Ausführung**

Um das Dashboard lokal auf deinem Rechner zu betreiben, folge diesen Schritten:

> 1. **Repository klonen:**  
>    `git clone https://github.com/DEIN_USERNAME/lotto-dashboard.git`  
>    `cd lotto-dashboard`  
> 2. **Virtuelle Umgebung erstellen und Abhängigkeiten installieren:**  
>    `python3 -m venv venv`  
>    `source venv/bin/activate  # Unter Windows: venv\Scripts\activate`  
>    `pip install -r requirements.txt`  
> 3. **App starten:**  
>    `streamlit run app.py`

## **👤 Über den Entwickler**

Dieses Dashboard wurde mit Leidenschaft für Datenanalyse und Webentwicklung mit Hilfe von Microsoft Copilot (AI) erstellt.  
**Nico Deufemia**  
Passionated 🇦🇹 Full Stack Web Developer
[LinkedIn-Profil](https://www.linkedin.com/in/ndeufemia/)  
---

*Hinweis: Lotto ist ein Glücksspiel. Die statistische Analyse historischer Daten kann keine zukünftigen Gewinne garantieren. Bitte spiele verantwortungsbewusst.*
