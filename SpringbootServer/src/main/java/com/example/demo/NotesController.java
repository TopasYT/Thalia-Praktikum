package com.example.demo;

import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.Comparator;
import java.util.List;
import java.util.stream.Stream;

import org.springframework.beans.factory.annotation.Value;
import org.springframework.core.io.FileSystemResource;
import org.springframework.core.io.Resource;
import org.springframework.http.ContentDisposition;
import org.springframework.http.HttpHeaders;
import org.springframework.http.MediaType;
import org.springframework.http.MediaTypeFactory;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.RestController;

@RestController // Rückgabewerte werden direkt als Antwort gesendet (JSON, Dateien, ...)
@RequestMapping("/api/notes") // Gemeinsamer URL-Anfang für alle Methoden dieser Klasse
public class NotesController {

  // Ein Eintrag in der Liste: Datei oder Ordner.
  // Wird automatisch zu JSON, z. B. {"name":"Audios","folder":true}
  public record NoteEntry(String name, boolean folder) {
  }

  // Liest den Wert "notes.dir" aus application.properties in dieses Feld
  @Value("${notes.dir}")
  private String notesDir;

  // GET /api/notes -> Inhalt des Notizen-Ordners als JSON,
  // z. B. [{"name":"Audios","folder":true},{"name":"a.md","folder":false}]
  // GET /api/notes?path=Images/2025 -> Inhalt eines Unterordners
  @GetMapping
  public ResponseEntity<List<NoteEntry>> listNotes(
      @RequestParam(defaultValue = "") String path) throws IOException {
    Path dir = resolveInside(path);

    // Ordner muss existieren (und innerhalb von notes liegen), sonst 404
    if (dir == null || !Files.isDirectory(dir)) {
      return ResponseEntity.notFound().build();
    }

    try (Stream<Path> stream = Files.list(dir)) {
      List<NoteEntry> entries = stream
          .filter((Path p) -> !p.getFileName().toString().startsWith(".")) // versteckte Einträge weglassen
          .map((Path p) -> new NoteEntry(p.getFileName().toString(), Files.isDirectory(p)))
          // Ordner zuerst, danach alphabetisch (Groß-/Kleinschreibung egal)
          .sorted(Comparator.comparing((NoteEntry e) -> !e.folder())
              .thenComparing(NoteEntry::name, String.CASE_INSENSITIVE_ORDER))
          .toList();
      return ResponseEntity.ok(entries);
    }
  }

  // GET /api/notes/test.md -> die Datei als Download
  // GET /api/notes/Images/2025/bild.png -> Datei aus einem Unterordner
  // GET /api/notes/Images/bild.png?inline=true -> Datei zum Anzeigen im Browser
  // (Vorschau für Bilder/Audios), mit richtigem Dateityp statt Download
  // {*path} nimmt den ganzen Rest der URL inklusive "/" auf (beginnt immer mit "/")
  @GetMapping("/{*path}")
  public ResponseEntity<Resource> download(
      @PathVariable String path,
      @RequestParam(defaultValue = "false") boolean inline) {
    Path file = resolveInside(path.startsWith("/") ? path.substring(1) : path);

    // Datei muss existieren (und innerhalb von notes liegen), sonst 404
    if (file == null || !Files.isRegularFile(file)) {
      return ResponseEntity.notFound().build();
    }

    Resource resource = new FileSystemResource(file);
    String fileName = file.getFileName().toString(); // nur der letzte Teil des Pfads, z. B. "bild.png"

    if (!inline) {
      // "attachment" sagt dem Browser: nicht anzeigen, sondern herunterladen.
      String disposition = ContentDisposition.attachment()
          .filename(fileName, StandardCharsets.UTF_8)
          .build()
          .toString();

      return ResponseEntity.ok()
          .header(HttpHeaders.CONTENT_DISPOSITION, disposition)
          .contentType(MediaType.APPLICATION_OCTET_STREAM) // "beliebige Binärdaten" -> kein Inline-Anzeigen von
                                                           // PDFs/Bildern
          .body(resource);
    }

    // Anzeigen statt herunterladen: Dateityp aus der Endung ermitteln, z. B. ".png" -> "image/png".
    // Unbekannte Endung -> "beliebige Binärdaten"
    MediaType mediaType = MediaTypeFactory.getMediaType(fileName)
        .orElse(MediaType.APPLICATION_OCTET_STREAM);

    // Textdateien (z. B. .html, .css, .js, die im Iframe angezeigt werden): Zeichensatz
    // mitschicken, sonst zeigt der Browser Umlaute evtl. falsch an.
    if (isText(mediaType)) {
      mediaType = new MediaType(mediaType, StandardCharsets.UTF_8);
    }

    // "inline" sagt dem Browser: direkt anzeigen bzw. abspielen.
    String disposition = ContentDisposition.inline()
        .filename(fileName, StandardCharsets.UTF_8)
        .build()
        .toString();

    // Sicherheit: SVG- und HTML-Dateien können JavaScript enthalten.
    // - "nosniff" (Browser nimmt den angegebenen Typ, statt selbst zu raten) setzt der
    // SecurityHeadersFilter für alle Antworten.
    // - "sandbox" in der Content-Security-Policy: Ruft jemand die Datei direkt auf,
    // läuft darin kein Skript.
    // Spulen bei Audio ("Range"-Anfragen, Antwort 206) erledigt Spring selbst.
    return ResponseEntity.ok()
        .header(HttpHeaders.CONTENT_DISPOSITION, disposition)
        .header("Content-Security-Policy",
            "sandbox; default-src 'none'; img-src 'self'; media-src 'self'; style-src 'unsafe-inline'")
        .contentType(mediaType)
        .body(resource);
  }

  // true bei Textformaten: alles mit "text/..." (HTML, CSS, Markdown, ...) und JavaScript.
  // SVG ("image/svg+xml") zählt nicht dazu, das zeigt der Browser als Bild an.
  private static boolean isText(MediaType mediaType) {
    return "text".equals(mediaType.getType())
        || "javascript".equals(mediaType.getSubtype());
  }

  // Macht aus einem relativen Pfad (z. B. "Images/bild.png") einen Pfad im Notizen-Ordner.
  // Sicherheit: Wer "../" oder einen absoluten Pfad angibt, soll nicht aus dem
  // Ordner ausbrechen können -> dann null (wird zu 404).
  private Path resolveInside(String relPath) {
    Path base = Path.of(notesDir).toAbsolutePath().normalize();
    Path target = base.resolve(relPath).normalize();
    return target.startsWith(base) ? target : null;
  }
}
