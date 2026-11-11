# Webserver-Entwicklung mit Java

## 1. Was ist Maven?

Apache Maven ist ein Software-Projektmanagement- und Build-Management-Werkzeug, das speziell für Java-Projekte entwickelt wurde. Es basiert auf dem Konzept eines Project Object Model (POM), das in einer zentralen XML-Datei namens pom.xml im Wurzelverzeichnis des Projekts definiert wird.

### Die Hauptaufgaben von Maven:

- Dependency Management (Abhängigkeitsverwaltung): Java-Projekte nutzen fast immer externe Bibliotheken (z. B. für Datenbankzugriffe oder Webserver). Früher musste man diese JAR-Dateien manuell herunterladen und in den Classpath einbinden. Maven lädt sie automatisch aus einem zentralen Repository (Maven Central) herunter und verwaltet Versionen sowie transitive Abhängigkeiten (also Abhängigkeiten, die deine Bibliotheken wiederum benötigen).

- Build-Automatisierung: Maven steuert den gesamten Lebenszyklus der Software-Erstellung durch standardisierte Phasen (clean, compile, test, package, install). Ein einfacher Befehl reicht aus, um den Quellcode zu kompilieren, Tests auszuführen und eine ausführbare Datei (z. B. eine JAR) zu erstellen.

- Einheitliche Projektstruktur: Maven erzwingt eine standardisierte Ordnerstruktur (z. B. src/main/java für Quellcode, src/main/resources für Konfigurationen, src/test/java für Tests), sodass sich Entwickler in jedem Maven-Projekt sofort zurechtfinden.

### Beispiel für eine pom.xml:

```xml
<project xmlns="http://maven.apache.org/POM/4.0.0"
         xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance"
         xsi:schemaLocation="http://maven.apache.org/POM/4.0.0 https://maven.apache.org/xsd/maven-4.0.0.xsd">
    <modelVersion>4.0.0</modelVersion>

    <groupId>com.example</groupId>
    <artifactId>demo-server</artifactId>
    <version>1.0.0</version>

    <properties>
        <maven.compiler.source>17</maven.compiler.source>
        <maven.compiler.target>17</maven.compiler.target>
    </properties>

    <!-- Hier werden externe Bibliotheken (Dependencies) eingebunden -->
    <dependencies>
        <dependency>
            <groupId>org.springframework.boot</groupId>
            <artifactId>spring-boot-starter-web</artifactId>
            <version>3.2.5</version>
        </dependency>
    </dependencies>
</project>
```

## 2. Was ist Spring Boot?

Spring Boot ist ein Open-Source-Framework auf Basis des etablierten Spring Frameworks. Während das klassische Spring-Framework für seine mächtige, aber oft sehr komplexe und XML-lastige Konfiguration bekannt war, setzt Spring Boot konsequent auf das Prinzip "Convention over Configuration" (Konvention vor Konfiguration).

### Kernmerkmale:

- Eigenständige (Standalone) Applikationen: Spring Boot bringt standardmäßig einen eingebetteten Webserver (meistens Apache Tomcat, alternativ Jetty oder Undertow) mit. Du musst die Anwendung nicht mehr als WAR-Datei mühsam auf einem externen Application Server installieren, sondern kannst sie direkt als ausführbare JAR-Datei starten.

- Auto-Configuration: Spring Boot analysiert automatisch, welche Bibliotheken sich in deinem Projektclasspath befinden, und konfiguriert die Anwendung im Hintergrund eigenständig vor (z. B. wird bei Einbindung von Web-Abhängigkeiten automatisch ein Webserver gestartet).

- Starters: Vorkonfigurierte Abhängigkeits-Pakete (z. B. spring-boot-starter-web), die alle notwendigen Bibliotheken für einen bestimmten Anwendungsbereich (Web, Datenbanken, Sicherheit) bündeln.

## 3. Warum sollte man Spring Boot verwenden?

1. Die Verwendung von Spring Boot bietet im Vergleich zu klassischem Java EE oder reinem Spring erhebliche Vorteile in der Praxis:

1. Massive Zeitersparnis: Dank der Auto-Konfiguration und der Starter-Pakete entfällt das manuelle Einrichten von Boilerplate-Code und XML-Konfigurationen. Ein funktionierender Webserver steht in wenigen Minuten.

1. Eingebetteter Webserver: Kein separates Deployment-Setup (wie WildFly, GlassFish oder externer Tomcat) nötig. Die Applikation bringt ihren Server direkt mit, was die Entwicklung, das Testen und das Deployment (insbesondere in Docker-Container und Cloud-Umgebungen) extrem vereinfacht.

1. Produktionsfertige Funktionen (Spring Boot Actuator): Bietet out-of-the-box Überwachungsfunktionen wie Gesundheitschecks (/actuator/health), Metriken und Umgebungsdetails, was für den Betrieb im Unternehmen unerlässlich ist.

1. Großes Ökosystem & Community: Da es sich um den Industriestandard für Enterprise-Java handelt, gibt es für fast jedes Problem bereits Lösungen, Dokumentationen und Plugins.

## 4. Wie baut man eine Spring Boot Applikation mit Maven?

Hier ist eine Schritt-für-Schritt-Anleitung inklusive Code für einen minimalen, lauffähigen REST-Webserver.

### Schritt 1: Die Maven-Projektstruktur anlegen

Erstelle manuell oder über deine IDE folgende Ordnerstruktur:

```xml
demo-server/
├── pom.xml
└── src/
    └── main/
        └── java/
            └── com/
                └── example/
                    └── demo/
                        ├── DemoApplication.java
                        └── HelloController.java
```

### Schritt 2: Die pom.xml konfigurieren

Wir nutzen das spring-boot-starter-parent als Eltern-POM, welches wichtige Grundeinstellungen und Versionskompatibilitäten vorgibt.

```xml
<?xml version="1.0" encoding="UTF-8"?>
<project xmlns="http://maven.apache.org/POM/4.0.0"
         xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance"
         xsi:schemaLocation="http://maven.apache.org/POM/4.0.0 https://maven.apache.org/xsd/maven-4.0.0.xsd">
    <modelVersion>4.0.0</modelVersion>

    <!-- Spring Boot Parent bündelt Standard-Konfigurationen und Versionen -->
    <parent>
        <groupId>org.springframework.boot</groupId>
        <artifactId>spring-boot-starter-parent</artifactId>
        <version>3.2.5</version>
        <relativePath/>
    </parent>

    <groupId>com.example</groupId>
    <artifactId>demo-server</artifactId>
    <version>1.0.0</version>
    <name>demo-server</name>

    <properties>
        <java.version>17</java.version>
    </properties>

    <dependencies>
        <!-- Starter für die Entwicklung von Web-Anwendungen und REST-APIs (inkl. eingebettetem Tomcat) -->
        <dependency>
            <groupId>org.springframework.boot</groupId>
            <artifactId>spring-boot-starter-web</artifactId>
        </dependency>
    </dependencies>

    <build>
        <plugins>
            <!-- Dieses Plugin sorgt dafür, dass Spring Boot eine ausführbare "Fat-JAR" bauen kann -->
            <plugin>
                <groupId>org.springframework.boot</groupId>
                <artifactId>spring-boot-maven-plugin</artifactId>
            </plugin>
        </plugins>
    </build>
</project>
```

### Schritt 3: Die Hauptklasse schreiben (DemoApplication.java)

Diese Klasse startet den eingebetteten Webserver und die Spring-Boot-Anwendung.

```xml
package com.example.demo;

import org.springframework.boot.SpringApplication;
import org.springframework.boot.autoconfigure.SpringBootApplication;

// Annotation, die Auto-Configuration und Component-Scanning aktiviert
@SpringBootApplication
public class DemoApplication {

    public static void main(String[] args) {
        // Startet den Webserver und die gesamte Applikation
        SpringApplication.run(DemoApplication.class, args);
    }
}
```

### Schritt 4: Einen REST-Controller erstellen (HelloController.java)

Ein Controller nimmt HTTP-Anfragen entgegen und gibt Antworten zurück.

```xml
package com.example.demo;

import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.RestController;

@RestController // Markiert die Klasse als REST-Endpunkt
public class HelloController {

    // Beantwortet GET-Anfragen unter der URL: http://localhost:8080/hello?name=Marc
    @GetMapping("/hello")
    public String sayHello(@RequestParam(value = "name", defaultValue = "Welt") String name) {
        return "Hallo " + name + "! Dein Spring Boot Webserver läuft erfolgreich.";
    }
}
```

### Schritt 5: Bauen und Ausführen mit Maven

Öffne dein Terminal im Projektverzeichnis (wo die pom.xml liegt) und führe folgende Maven-Befehle aus:

#### 1. Projekt bauen (Paket schnüren):

```xml
mvn clean package
```

Dadurch wird der Code kompiliert, Tests laufen gelassen und im Ordner target/ eine ausführbare JAR-Datei (z. B. demo-server-1.0.0.jar) erzeugt.

#### 2. Anwendung starten:

Entweder direkt über Maven:

```xml
mvn spring-boot:run
```

Oder über die gebaute JAR-Datei:

```xml
java -jar target/demo-server-1.0.0.jar
```

#### 3. Testen:

Öffne deinen Webbrowser oder ein Tool wie `xmlcurl` bzw. Postman und rufe folgende URL auf:
`http://localhost:8080/hello?name=Marc`
