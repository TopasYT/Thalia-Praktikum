import { NoteEntryType } from "../model/NoteEntryType";

/**
 * Fehler bei einem API-Aufruf, mit HTTP-Statuscode (z. B. 404).
 */
export class HttpError extends Error {
  public readonly status: number;

  constructor(nStatus: number) {
    super(`HTTP ${nStatus}`);
    this.name = "HttpError";
    this.status = nStatus;
  }
}

/**
 * Zentrale Service-Schicht für die REST-API des Spring-Boot-Backends.
 *
 * GET {base}                -> Inhalt des Notizen-Ordners,
 *                              z. B. [{"name":"Audios","folder":true},{"name":"a.md","folder":false}]
 * GET {base}?path={ordner}  -> Inhalt eines Unterordners, z. B. ?path=Images/2025
 * GET {base}/{pfad}         -> Inhalt einer Datei (wird als Download ausgeliefert),
 *                              z. B. /Images/2025/bild.png
 * GET {base}/{pfad}?inline=true -> Datei zum Anzeigen (Vorschau für Bilder/Audios)
 *
 * Die Basis-URL kommt aus manifest.json (sap.app/dataSources/notesApi).
 */
export default class NotesService {
  private readonly _sBaseUrl: string;

  /**
   * @param sBaseUrl Basis-URL der Notizen-API, z. B. "/api/notes" (ein "/" am Ende wird entfernt)
   */
  constructor(sBaseUrl: string) {
    // Ohne "/" am Ende: Spring unterscheidet "/api/notes" und "/api/notes/" (Letzteres = 404)
    this._sBaseUrl = sBaseUrl.replace(/\/+$/, "");
  }

  /**
   * Lädt die Einträge (Dateien und Ordner) eines Ordners.
   * @param sPath relativer Ordnerpfad, z. B. "Images/2025" ("" = Notizen-Ordner selbst)
   * @throws HttpError z. B. mit Status 404, wenn der Ordner nicht existiert
   */
  public async getEntries(sPath: string): Promise<NoteEntryType[]> {
    const sUrl = sPath
      ? `${this._sBaseUrl}?path=${encodeURIComponent(sPath)}`
      : this._sBaseUrl;
    const oResponse = await fetch(sUrl, {
      headers: { Accept: "application/json" },
    });
    if (!oResponse.ok) {
      throw new HttpError(oResponse.status);
    }
    const vData: unknown = await oResponse.json();
    if (!Array.isArray(vData)) {
      throw new Error("Unerwartete Antwort der API");
    }
    return vData.filter(
      (vItem): vItem is NoteEntryType =>
        typeof vItem === "object" &&
        vItem !== null &&
        typeof (vItem as NoteEntryType).name === "string" &&
        typeof (vItem as NoteEntryType).folder === "boolean"
    );
  }

  /**
   * Lädt den Inhalt einer Textdatei (für die Vorschau).
   * @param sPath relativer Dateipfad, z. B. "Images/notiz.md"
   */
  public async getNoteText(sPath: string): Promise<string> {
    const oResponse = await fetch(this.getDownloadUrl(sPath));
    if (!oResponse.ok) {
      throw new HttpError(oResponse.status);
    }
    return oResponse.text();
  }

  /**
   * URL zum Herunterladen einer Datei.
   * @param sPath relativer Dateipfad, z. B. "Images/bild.png"
   */
  public getDownloadUrl(sPath: string): string {
    return `${this._sBaseUrl}/${this._encodePath(sPath)}`;
  }

  /**
   * URL zum Anzeigen im Browser (Bild/Audio): richtiger Dateityp, kein Download.
   * @param sPath relativer Dateipfad, z. B. "Images/bild.png"
   */
  public getInlineUrl(sPath: string): string {
    return `${this.getDownloadUrl(sPath)}?inline=true`;
  }

  /**
   * Kodiert jeden Pfadteil einzeln, die "/" bleiben erhalten.
   * Ein kodierter Schrägstrich (%2F) würde vom Server abgelehnt.
   */
  private _encodePath(sPath: string): string {
    return sPath
      .split("/")
      .map((sPart) => encodeURIComponent(sPart))
      .join("/");
  }
}
