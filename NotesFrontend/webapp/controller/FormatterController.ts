import BaseController from "./BaseController";

/**
 * @namespace org.hperlickNotes.controller
 */
export default class FormatterController extends BaseController {
  /**
   * Gibt die Dateiendung für die Anzeige zurück, z. B. "md" -> "MD".
   *
   * @param sExtension - Endung ohne Punkt aus dem ViewModel
   */
  public formatExtension(sExtension: string): string {
    return sExtension ? sExtension.toUpperCase() : "–";
  }

  /**
   * Gibt ein passendes Icon zur Dateiendung zurück.
   *
   * @param sExtension - Endung ohne Punkt aus dem ViewModel
   */
  public formatNoteIcon(sExtension: string): string {
    switch (sExtension) {
      case "md":
      case "txt":
        return "sap-icon://document-text";
      case "abap":
      case "java":
      case "js":
      case "ts":
      case "json":
      case "xml":
      case "sql":
      case "html":
      case "css":
        return "sap-icon://source-code";
      case "pdf":
        return "sap-icon://pdf-attachment";
      case "png":
      case "jpg":
      case "jpeg":
      case "gif":
      case "svg":
        return "sap-icon://picture";
      case "mp3":
      case "wav":
      case "m4a":
        return "sap-icon://sound";
      default:
        return "sap-icon://document";
    }
  }

  /**
   * Titel der Liste mit Anzahl der angezeigten Notizen.
   *
   * @param nCount - Anzahl der (gefilterten) Einträge
   */
  public formatNotesCount(nCount: number): string {
    return this.getI18nText("notes.count", nCount ?? 0);
  }
}
