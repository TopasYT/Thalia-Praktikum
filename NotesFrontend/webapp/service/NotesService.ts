/**
 * Zentrale Service-Schicht für die bestehende REST-API des Spring-Boot-Backends.
 *
 * GET {base}         -> Liste aller Dateinamen, z. B. ["a.md","b.abap"]
 * GET {base}{name}   -> Inhalt der Datei (wird als Download ausgeliefert)
 *
 * Die Basis-URL kommt aus manifest.json (sap.app/dataSources/notesApi).
 */
export default class NotesService {
  private readonly _sBaseUrl: string;

  /**
   * @param sBaseUrl Basis-URL der Notizen-API (mit abschließendem "/")
   */
  constructor(sBaseUrl: string) {
    this._sBaseUrl = sBaseUrl.endsWith("/") ? sBaseUrl : `${sBaseUrl}/`;
  }

  /**
   * Lädt die Namen aller Notizen-Dateien.
   */
  public async getNoteNames(): Promise<string[]> {
    const oResponse = await fetch(this._sBaseUrl, {
      headers: { Accept: "application/json" },
    });
    if (!oResponse.ok) {
      throw new Error(`HTTP ${oResponse.status}`);
    }
    const vData: unknown = await oResponse.json();
    if (!Array.isArray(vData)) {
      throw new Error("Unerwartete Antwort der API");
    }
    return vData.filter((vItem): vItem is string => typeof vItem === "string");
  }

  /**
   * Lädt den Inhalt einer Textdatei (für die Vorschau).
   * @param sName Dateiname
   */
  public async getNoteText(sName: string): Promise<string> {
    const oResponse = await fetch(this.getDownloadUrl(sName));
    if (!oResponse.ok) {
      throw new Error(`HTTP ${oResponse.status}`);
    }
    return oResponse.text();
  }

  /**
   * URL zum Herunterladen einer Datei.
   * @param sName Dateiname
   */
  public getDownloadUrl(sName: string): string {
    return this._sBaseUrl + encodeURIComponent(sName);
  }
}
