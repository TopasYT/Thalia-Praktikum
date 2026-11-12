package com.example.demo;

import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.List;
import java.util.stream.Stream;

import org.springframework.beans.factory.annotation.Value;
import org.springframework.core.io.FileSystemResource;
import org.springframework.core.io.Resource;
import org.springframework.http.ContentDisposition;
import org.springframework.http.HttpHeaders;
import org.springframework.http.MediaType;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

@RestController // Rückgabewerte werden direkt als Antwort gesendet (JSON, Dateien, ...)
@RequestMapping("/api/notes") // Gemeinsamer URL-Anfang für alle Methoden dieser Klasse
public class NotesController {

  // Liest den Wert "notes.dir" aus application.properties in dieses Feld
  @Value("${notes.dir}")
  private String notesDir;

  // GET /api/notes -> Liste aller Dateinamen als JSON, z. B. ["a.md","b.pdf"]
  @GetMapping
  public List<String> listNotes() throws IOException {
    Path dir = Path.of(notesDir).toAbsolutePath().normalize();

    try (Stream<Path> stream = Files.list(dir)) {
      return stream
          .filter(Files::isRegularFile) // nur Dateien, keine Unterordner
          .map((Path p) -> p.getFileName().toString()) // vom Pfad nur den Dateinamen nehmen
          .sorted() // alphabetisch sortieren
          .toList();
    }
  }

  // GET /api/notes/test.md -> die Datei als Download
  @GetMapping("/{name}")
  public ResponseEntity<Resource> download(@PathVariable String name) {
    Path base = Path.of(notesDir).toAbsolutePath().normalize();
    Path file = base.resolve(name).normalize();

    // Sicherheit: Wer "../" in die URL schreibt, soll nicht aus dem Ordner
    // ausbrechen können.
    // Außerdem: Datei muss existieren, sonst 404.
    if (!file.startsWith(base) || !Files.isRegularFile(file)) {
      return ResponseEntity.notFound().build();
    }

    Resource resource = new FileSystemResource(file);

    // "attachment" sagt dem Browser: nicht anzeigen, sondern herunterladen.
    String disposition = ContentDisposition.attachment()
        .filename(name, StandardCharsets.UTF_8)
        .build()
        .toString();

    return ResponseEntity.ok()
        .header(HttpHeaders.CONTENT_DISPOSITION, disposition)
        .contentType(MediaType.APPLICATION_OCTET_STREAM) // "beliebige Binärdaten" -> kein Inline-Anzeigen von
                                                         // PDFs/Bildern
        .body(resource);
  }
}
