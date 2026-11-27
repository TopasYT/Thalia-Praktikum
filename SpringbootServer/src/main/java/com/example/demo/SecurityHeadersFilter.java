package com.example.demo;

import java.io.IOException;
import java.util.LinkedHashMap;
import java.util.Map;

import org.springframework.stereotype.Component;
import org.springframework.web.filter.OncePerRequestFilter;

import jakarta.servlet.FilterChain;
import jakarta.servlet.ServletException;
import jakarta.servlet.http.HttpServletRequest;
import jakarta.servlet.http.HttpServletResponse;

// Setzt bei JEDER Antwort des Servers (REST-API, Notizen-App, Minesweeper, Fehlerseiten)
// dieselben Sicherheits-Header. Vorlage war eine Go-Funktion "setDefaultResponseHeaders".
//
// Bewusst NICHT enthalten:
// - "Access-Control-Allow-Origin": App und API liegen auf demselben Server (localhost:8080).
//   Im Dev-Modus leitet der UI5-Server /api per Proxy weiter. CORS wird also nicht gebraucht,
//   ohne den Header ist es strenger.
// - Eine globale "Content-Security-Policy": OpenUI5 braucht dafür Ausnahmen, eigenes Thema.
//   Nur Medien-Dateien bekommen eine eigene CSP, siehe NotesController.
//
// @Component reicht: Spring Boot meldet den Filter damit automatisch für alle Anfragen an.
@Component
public class SecurityHeadersFilter extends OncePerRequestFilter {

  // LinkedHashMap: Die Header erscheinen in genau dieser Reihenfolge in der Antwort.
  private static final Map<String, String> HEADERS = new LinkedHashMap<>();

  static {
    // Fremde Fenster (z. B. per window.open) bekommen keinen Zugriff auf unsere Seite.
    HEADERS.put("Cross-Origin-Opener-Policy", "same-origin");
    // Unsere Dateien (Bilder, Audio, ...) dürfen nur von unseren eigenen Seiten eingebunden werden.
    HEADERS.put("Cross-Origin-Resource-Policy", "same-origin");
    // Der Browser soll die Seite in einem eigenen Prozess/Speicherbereich halten.
    HEADERS.put("Origin-Agent-Cluster", "?1");
    // Beim Klick auf Links wird nicht verraten, von welcher Seite man kommt.
    HEADERS.put("Referrer-Policy", "no-referrer");
    // Kein vorsorgliches DNS-Auflösen von Links (verrät sonst, welche Links auf der Seite stehen).
    HEADERS.put("X-DNS-Prefetch-Control", "off");
    // Alter Internet Explorer: Downloads nicht direkt im Kontext der Seite öffnen.
    HEADERS.put("X-Download-Options", "noopen");
    // Unsere Seiten dürfen nur von uns selbst in einem <iframe> angezeigt werden (Schutz vor
    // "Clickjacking").
    HEADERS.put("X-Frame-Options", "SAMEORIGIN");
    // Flash/PDF-Plugins dürfen keine Richtlinien-Dateien von uns laden.
    HEADERS.put("X-Permitted-Cross-Domain-Policies", "none");
    // Den alten XSS-Filter der Browser absichtlich ausschalten, er hat selbst Lücken verursacht.
    HEADERS.put("X-XSS-Protection", "0");
    // Der Browser nimmt den angegebenen Dateityp, statt selbst zu raten. Wichtig z. B. bei
    // hochgeladenen Dateien, die sonst als HTML/Skript ausgeführt werden könnten.
    HEADERS.put("X-Content-Type-Options", "nosniff");
  }

  @Override
  protected void doFilterInternal(HttpServletRequest request, HttpServletResponse response,
      FilterChain filterChain) throws ServletException, IOException {
    // setHeader (nicht addHeader): Läuft der Filter für dieselbe Antwort mehrfach,
    // steht jeder Header trotzdem nur einmal drin.
    HEADERS.forEach(response::setHeader);
    filterChain.doFilter(request, response);
  }

  // Auch Fehlerseiten (z. B. 404) sollen die Header bekommen.
  @Override
  protected boolean shouldNotFilterErrorDispatch() {
    return false;
  }
}
