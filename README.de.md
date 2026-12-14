# Groly für Home Assistant

[![Open your Home Assistant instance and open a repository inside the Home Assistant Community Store.](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=mattiri&repository=groly&category=integration)

Bringe die Einkaufslisten von [Groly](https://github.com/peterthepeter/groly) –
einer selbst gehosteten App für Einkaufslisten, Checklisten, Rezepte und
Meal-Planning – nach Home Assistant. Die Integration meldet sich mit deinem
Groly-Konto an deinem Groly-Server an, zeigt jede Liste, auf die dein Konto
Zugriff hat, als native **To-do-Liste** und hält beide Seiten synchron: Einträge,
die du in Home Assistant hinzufügst, abhakst, umbenennst oder löschst, werden
nach Groly zurückgeschrieben – und Änderungen in Groly erscheinen mit dem
nächsten Update in Home Assistant.

## Funktionen

- **Eine To-do-Listen-Entität pro Groly-Liste** – alle Listen deines Kontos, auch
  mit dir geteilte Listen, erscheinen im Home-Assistant-Dashboard *To-do-Listen*.
- **Zweiwege-Synchronisation**: Einträge hinzufügen, abhaken, wieder öffnen,
  umbenennen und löschen – jede Änderung wird an die Groly-API geschickt, die
  Liste wird sofort neu geladen.
- **Menge als Beschreibung**: Die Mengenangabe eines Groly-Eintrags wird in Home
  Assistant als Beschreibung des Eintrags angezeigt (und als Mengenangabe
  zurückgeschrieben).
- **Automatische Neu-Anmeldung**, wenn die Groly-Session abgelaufen ist.
- **Abfrage alle 60 Sekunden**. Mehrere Groly-Konten können nebeneinander
  eingerichtet werden (ein Konfigurationseintrag pro Groly-Benutzer).
- Vollständige Einrichtung über die Oberfläche, inklusive Dialog zum späteren
  Ändern von URL oder Zugangsdaten.

## Voraussetzungen

- Eine laufende **Groly**-Instanz ([peterthepeter/groly](https://github.com/peterthepeter/groly)),
  die Home Assistant erreichen kann, sowie ein Groly-Benutzerkonto. Die
  Integration nutzt dieselbe API wie die Groly-Weboberfläche – ein normales
  Groly-Login genügt.
- Home Assistant **2025.4** oder neuer (getestet mit 2026.12).

## Installation

### HACS (empfohlen)

1. Klicke oben auf den Button, um das Repository zu HACS hinzuzufügen, oder füge
   es manuell hinzu: `Einstellungen` → `Geräte & Dienste` → `HACS` → `⋮` →
   `Benutzerdefinierte Repositories`, Repository `mattiri/groly`, Kategorie
   *Integration*.
2. Installiere **Groly** über HACS.
3. Home Assistant neu starten.

### Manuelle Installation

1. Kopiere den Ordner `custom_components/groly` in das `custom_components`-
   Verzeichnis deiner Home-Assistant-Konfiguration.
2. Home Assistant neu starten.

## Konfiguration

1. `Einstellungen` → `Geräte & Dienste` → `Integration hinzufügen` → nach
   **Groly** suchen.
2. Eingeben:
   - **Groly URL** – die Basis-URL deiner Groly-Instanz, z. B.
     `https://groly.example.com`
   - **Benutzername** und **Passwort** – dein Groly-Konto.
3. Absenden. Home Assistant meldet sich an, prüft die Session und legt pro Liste
   eine To-do-Listen-Entität an.

URL und Zugangsdaten lassen sich später über den *Konfigurieren*-Dialog der
Integration ändern.

## Entitäten

| Entität | Beschreibung |
| --- | --- |
| `todo` | Eine To-do-Listen-Entität pro Groly-Liste, benannt nach der Liste. Ihr Status ist die Zahl der offenen Einträge. Einträge können hinzugefügt, umbenannt, abgehakt/wieder geöffnet und gelöscht werden; die Mengenangabe aus Groly wird als Beschreibung des Eintrags übernommen. |

Die üblichen To-do-Listen-Dienste (`todo.add_item`, `todo.update_item`,
`todo.remove_item`, …) und Trigger (`todo.item_added`, `todo.item_completed`, …)
funktionieren mit diesen Entitäten – Listen lassen sich also auch per Automation
oder über Assist füllen.

## Hinweise und Einschränkungen

- Die Integration fragt Groly alle 60 Sekunden ab; Push-Updates von Groly gibt es
  nicht.
- Das Umbenennen eines Eintrags wird in Groly als „Löschen und neu anlegen“
  umgesetzt, der Eintrag bekommt also eine neue Groly-ID. Der Abhak-Status bleibt
  erhalten.
- Die Anmeldung nutzt das Session-Cookie von Groly, genau wie die
  Groly-Weboberfläche. Die Zugangsdaten werden im Konfigurationseintrag von
  Home Assistant gespeichert.
- Ob ein Eintrag in Home Assistant als erledigt angezeigt wird, folgt dem
  *Abgehakt*-Kennzeichen des Eintrags in Groly.

## Debugging

Ergänze in der `configuration.yaml` und starte Home Assistant neu:

```yaml
logger:
  logs:
    custom_components.groly: debug
```

## Danksagung

- Integration von [Matti Riemer](https://github.com/mattiri).
- [Groly](https://github.com/peterthepeter/groly) selbst – die selbst gehostete
  App für Einkaufslisten und Meal-Planning, mit der diese Integration sich
  verbindet – wurde von [peterthepeter](https://github.com/peterthepeter)
  entwickelt und steht unter der Lizenz AGPL-3.0.

## Haftungsausschluss

Dies ist eine Community-Integration. Sie steht in keiner Verbindung zum
Groly-Projekt und wird von diesem weder unterstützt noch befürwortet.

## Lizenz

Copyright 2026 Matti Riemer

Dieses Projekt steht unter der [Apache License 2.0](LICENSE) – derselben
Lizenz wie Home Assistant selbst.
