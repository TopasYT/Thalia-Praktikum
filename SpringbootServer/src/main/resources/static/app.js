// Elemente der Seite über ihre id suchen
const statusEl = document.getElementById("status");
const listEl = document.getElementById("notes-list");

// async/await: "warte, bis der Server geantwortet hat, ohne die Seite einzufrieren"
async function loadNotes() {
  try {
    const response = await fetch("/api/notes"); // schickt GET /api/notes an den Server
    if (!response.ok) {
      throw new Error("Server antwortete mit Status " + response.status);
    }
    const names = await response.json(); // JSON-Text in ein JavaScript-Array umwandeln

    if (names.length === 0) {
      statusEl.textContent = "Keine Notizen gefunden.";
      return;
    }
    statusEl.textContent = ""; // Statusmeldung leeren

    for (const name of names) {
      const li = document.createElement("li"); // neues <li> erzeugen
      const a = document.createElement("a"); // neues <a> (Link) erzeugen

      // encodeURIComponent macht Sonderzeichen und Leerzeichen URL-tauglich
      a.href = "/api/notes/" + encodeURIComponent(name);
      a.textContent = name; // sichtbarer Linktext
      a.setAttribute("download", name); // Hinweis an den Browser: herunterladen

      li.appendChild(a); // Link in <li> stecken
      listEl.appendChild(li); // <li> in die Liste stecken
    }
  } catch (error) {
    statusEl.textContent = "Fehler beim Laden: " + error.message;
  }
}

loadNotes(); // Funktion beim Laden der Seite aufrufen
