# 📅 Weekplanner

Een moderne en gebruiksvriendelijke weekplanner applicatie gemaakt met Python en Tkinter. Plan je week met taken, afspraken en deadlines per dag.

## ✨ Features

- **Weekweergave**: Bekijk je hele week in één oogopslag (maandag t/m zondag)
- **Taken beheren**: Voeg taken toe, bewerk ze of verwijder ze
- **Tijd specificeren**: Voeg een tijd toe aan je taken voor betere planning
- **Beschrijvingen**: Voeg uitgebreide beschrijvingen toe aan je taken
- **Status bijhouden**: Markeer taken als voltooid met een checkbox
- **Week navigatie**: Navigeer gemakkelijk tussen weken
- **Vandaag knop**: Spring snel terug naar de huidige week
- **Data opslag**: Alle taken worden automatisch opgeslagen in JSON formaat
- **Moderne interface**: Mooie, kleurrijke gebruikersinterface

## 🚀 Installatie

### Vereisten

- Python 3.7 of hoger
- Geen extra dependencies nodig (gebruikt alleen standaard Python bibliotheken)

### Installatie stappen

1. Clone deze repository:
```bash
git clone https://github.com/jouw-username/weekplanner.git
cd weekplanner
```

2. (Optioneel) Maak een virtuele omgeving:
```bash
python -m venv venv
source venv/bin/activate  # Op Windows: venv\Scripts\activate
```

3. Start de applicatie:
```bash
python weekplanner.py
```

## 💻 Gebruik

### Taken Toevoegen

1. Klik op de "+ Taak Toevoegen" knop onderaan een dag
2. Vul de titel in (verplicht)
3. Optioneel: voeg een tijd toe (bijv. "14:30")
4. Optioneel: voeg een beschrijving toe
5. Klik op "Opslaan"

### Taken Bewerken

1. Klik op het ✏️ (bewerken) icoon naast een taak
2. Wijzig de gewenste velden
3. Klik op "Opslaan"

### Taken Verwijderen

1. Klik op het 🗑️ (verwijderen) icoon naast een taak
2. Bevestig de verwijdering

### Taken Voltooien

- Klik op het checkboxje naast een taak om deze als voltooid te markeren
- Klik nogmaals om de voltooi-status ongedaan te maken

### Navigeren Tussen Weken

- Klik op "◀ Vorige Week" om een week terug te gaan
- Klik op "Volgende Week ▶" om een week vooruit te gaan
- Klik op "📌 Vandaag" om terug te springen naar de huidige week

## 📁 Bestandsstructuur

```
weekplanner/
├── weekplanner.py          # Hoofdapplicatie
├── weekplanner_data.json   # Opgeslagen taken (wordt automatisch aangemaakt)
├── README.md               # Deze file
└── requirements.txt        # Dependencies (geen externe nodig)
```

## 🔧 Technische Details

- **GUI Framework**: Tkinter (standaard Python)
- **Data opslag**: JSON formaat
- **Data bestand**: `weekplanner_data.json` (wordt automatisch aangemaakt in dezelfde directory)

## 📝 Data Formaat

De taken worden opgeslagen in JSON formaat:
```json
{
  "2024-01-15": [
    {
      "title": "Vergadering met team",
      "time": "14:30",
      "description": "Bespreken van het nieuwe project",
      "completed": false
    }
  ]
}
```

## 🎨 Screenshots

*Voeg hier screenshots toe van je applicatie als je wilt!*

## 🤝 Bijdragen

Bijdragen zijn welkom! Voel je vrij om:
- Issues te openen voor bugs of nieuwe features
- Pull requests in te dienen
- De applicatie te verbeteren

## 📄 Licentie

Dit project is open source en beschikbaar onder de MIT licentie.

## 👤 Auteur

Gemaakt met ❤️ voor betere planning en organisatie.

## 🔮 Toekomstige Features

- [ ] Herhalende taken
- [ ] Categorieën/tags voor taken
- [ ] Kleuren voor verschillende soorten taken
- [ ] Export naar CSV/PDF
- [ ] Notificaties/reminders
- [ ] Zoekfunctie
- [ ] Donkere modus

## 💡 Tips

- Gebruik de tijdvelden voor belangrijke deadlines
- Voeg beschrijvingen toe voor meer context
- Gebruik de "Vandaag" knop om snel terug te keren naar de huidige week
- Je data wordt automatisch opgeslagen bij het sluiten van de applicatie

---

**Veel planning plezier! 📅✨**
