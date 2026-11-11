# Webserver-Entwicklung mit Java

## 1. Was ist Maven?

Maven ist ein Projektmanagement- und Build-Management-Werkzeug für Java-Projekte, das auf dem Project Object Model basiert. Es automatisiert die Verwaltung von Abhängigkeiten, steuert den Software-Build-Lebenszyklus und erzwingt eine standardisierte Projektstruktur.

## 2. Was ist Spring Boot?

Spring Boot ist ein Framework auf Basis des Spring-Ökosystems, das konsequent auf das Prinzip der Konvention vor Konfiguration setzt. Es stellt vorkonfigurierte Starter-Abhängigkeiten zur Verfügung und bringt standardmäßig einen eingebetteten Webserver mit.

## 3. Warum sollte man Spring Boot verwenden?

Durch automatische Konfigurationen und integrierte Server entfällt die manuelle Ersteinrichtung, was die Entwicklungszeit drastisch verkürzt. Zudem vereinfacht es das Deployment von eigenständigen Applikationen und bietet moderne Funktionen für den Produktionsbetrieb out of the box.

## 4. Wie baut man eine Spring Boot Applikation mit Maven?

Man legt ein Maven-Projekt mit der entsprechenden Ordnerstruktur an und konfiguriert die `pom.xml` mit dem `spring-boot-starter-parent` sowie den notwendigen Web-Abhängigkeiten und dem Build-Plugin. Anschließend erstellt man die Hauptklasse mit der `@SpringBootApplication`-Annotation, implementiert einen REST-Controller und führt das Projekt über die Maven-Build-Phasen oder das integrierte Plugin aus.
