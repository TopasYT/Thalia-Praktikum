import BaseController from "./BaseController";
import encodeXML from "sap/base/security/encodeXML";

/**
 * @namespace org.hperlickNotes.controller
 */
export default class FormatterController extends BaseController {
  /**
   * Gibt den Typ für die Anzeige zurück, z. B. "md" -> "MD", bei Ordnern "Ordner".
   *
   * @param sExtension - Endung ohne Punkt aus dem ViewModel
   * @param bFolder - true bei Ordnern
   */
  public formatExtension(sExtension: string, bFolder: boolean): string {
    if (bFolder) {
      return this.getI18nText("notes.folder");
    }
    return sExtension ? sExtension.toUpperCase() : "–";
  }

  /**
   * Zeilentyp: Ordner mit Pfeil ("Navigation"), Dateien nur anklickbar ("Active").
   *
   * @param bFolder - true bei Ordnern
   */
  public formatItemType(bFolder: boolean): string {
    return bFolder ? "Navigation" : "Active";
  }

  /**
   * Gibt ein passendes Icon zur Dateiendung zurück, bei Ordnern ein Ordner-Icon.
   *
   * @param sExtension - Endung ohne Punkt aus dem ViewModel
   * @param bFolder - true bei Ordnern
   */
  public formatNoteIcon(sExtension: string, bFolder: boolean): string {
    if (bFolder) {
      return "sap-icon://folder-blank";
    }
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
   * HTML für den Audio-Player in der Vorschau (OpenUI5 hat kein eigenes Audio-Control).
   * Leere URL -> kein Player (dadurch stoppt die Wiedergabe beim Schließen).
   *
   * @param sUrl - URL der Audiodatei
   */
  public formatAudioHtml(sUrl: string): string {
    if (!sUrl) {
      return "";
    }
    // URL für HTML maskieren, damit Sonderzeichen im Dateinamen nichts kaputt machen
    return `<audio class="thaliaNotesPreviewAudio" controls preload="metadata" src="${encodeXML(sUrl)}"></audio>`;
  }

  /**
   * HTML für die Iframe-Vorschau (HTML, JS, CSS).
   * "sandbox" ohne Werte: keine Skripte, keine Formulare, keine Popups und ein fremder
   * Origin. Eine HTML-Datei kann so nicht auf die App oder die API zugreifen.
   * Leere URL -> kein Iframe (dadurch verschwindet es beim Schließen).
   *
   * @param sUrl - URL der Datei
   */
  public formatFrameHtml(sUrl: string): string {
    if (!sUrl) {
      return "";
    }
    // URL für HTML maskieren, damit Sonderzeichen im Dateinamen nichts kaputt machen
    return `<iframe class="thaliaNotesPreviewFrame" sandbox="" src="${encodeXML(sUrl)}" title="${encodeXML(this.getI18nText("action.preview"))}"></iframe>`;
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
