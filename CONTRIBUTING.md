# Bijdragen aan cbsmcp

Allereerst bedankt dat je wilt bijdragen aan dit project! Zonder jouw input
wordt dit nooit een beter open source project.

> **For non-Dutch readers**: contributions in English are welcome. Open an
> issue or pull request in either language.

## Code of Conduct

Dit project hanteert een [Code of Conduct](CODE_OF_CONDUCT.md). Door bij te
dragen aan dit project ga je akkoord met de voorwaarden hiervan.

## Hoe kan je bijdragen?

### Meld een bug

Heb je een bug gevonden? Maak dan een
[issue](https://github.com/MinFin-NL/cbsmcp/issues) aan met:

- Een duidelijke en beschrijvende titel
- Stappen om de bug te reproduceren (welke tool, met welke parameters)
- Verwacht gedrag vs. daadwerkelijk gedrag
- Foutmeldingen of serverlogs (indien van toepassing)
- Je omgeving (OS, Python-versie, MCP-client)

Beveiligingsproblemen meld je niet via een issue, maar zoals beschreven in
[SECURITY.md](SECURITY.md).

### Features voorstellen

Heb je een idee voor een nieuwe feature? Open een issue met:

- Een duidelijke beschrijving van de feature
- Waarom deze feature waardevol zou zijn
- Eventuele voorbeelden van CBS-tabellen of vragen waarbij het helpt

### Documentatie verbeteren

Documentatie kan altijd beter! Pull requests voor verbeteringen aan de
documentatie zijn zeer welkom.

## Ontwikkelproces

1. Fork de repository en maak een branch vanaf `main`:

   ```bash
   git checkout -b mijn-wijziging
   ```

2. Zet een lokale omgeving op (Python 3.12):

   ```bash
   python -m venv .venv
   source .venv/bin/activate
   pip install -r requirements.txt
   ```

3. Draai de server lokaal en test je wijziging met een MCP-client, bijvoorbeeld
   de [MCP Inspector](https://github.com/modelcontextprotocol/inspector):

   ```bash
   export MCP_SHARED_SECRET=dev-secret
   python server.py
   ```

   De server luistert op `http://localhost:8080/mcp`. Stuur de header
   `Authorization: Bearer dev-secret` mee.

4. Houd wijzigingen klein en gericht. De tool-docstrings in `server.py` worden
   aan het taalmodel getoond: pas ze aan als het gedrag van een tool verandert,
   en werk de README bij.

5. Commit met een duidelijke boodschap, push je branch en open een pull request
   naar `main`. Beschrijf wat je hebt veranderd en hoe je het hebt getest.

## Licentie

Door bij te dragen aan dit project ga je ermee akkoord dat je bijdragen worden
gelicenseerd onder de [EUPL-1.2](LICENSE.md) licentie. Dit betekent dat:

- Je het auteursrecht behoudt op je bijdragen
- Je bijdragen beschikbaar komen onder dezelfde open source licentie
- De code gebruikt mag worden door andere overheidsorganisaties

---

Bedankt voor je bijdrage!

_Dit project wordt onderhouden door Ministry of Finance (The Netherlands) en de
open source community._
