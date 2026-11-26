import JSONModel from "sap/ui/model/json/JSONModel";
import Device from "sap/ui/Device";
import { NoteType, PreviewType } from "./NoteType";
import { NoteEntryType } from "./NoteEntryType";

/**
 * Dateiendungen, deren Inhalt als Text in der Vorschau angezeigt werden kann.
 */
const A_TEXT_EXTENSIONS = [
  "md",
  "txt",
  "abap",
  "java",
  "js",
  "ts",
  "json",
  "xml",
  "yaml",
  "yml",
  "properties",
  "sql",
  "csv",
  "log",
  "html",
  "css",
];

/**
 * Dateiendungen von Bildern, die in der Vorschau angezeigt werden.
 */
const A_IMAGE_EXTENSIONS = ["png", "jpg", "jpeg", "gif", "webp", "bmp", "svg"];

/**
 * Dateiendungen von Audiodateien, die in der Vorschau abgespielt werden.
 */
const A_AUDIO_EXTENSIONS = ["mp3", "wav", "ogg", "m4a", "aac", "flac"];

/**
 * Art der Vorschau anhand der Dateiendung.
 * @param sExtension Endung in Kleinbuchstaben ohne Punkt, z. B. "png"
 */
function getPreviewType(sExtension: string): PreviewType {
  if (A_TEXT_EXTENSIONS.includes(sExtension)) {
    return "text";
  }
  if (A_IMAGE_EXTENSIONS.includes(sExtension)) {
    return "image";
  }
  if (A_AUDIO_EXTENSIONS.includes(sExtension)) {
    return "audio";
  }
  return "";
}

export default {
  /**
   * Erstellt ein Model mit den Geräteinformationen (Gerätetyp, Orientierung, etc.)
   */
  createDeviceModel(): JSONModel {
    const oModel = new JSONModel(Device);
    oModel.setDefaultBindingMode("OneWay");
    return oModel;
  },

  /**
   * Wandelt einen Eintrag des Backends in einen Listeneintrag um.
   * @param oEntry Eintrag, z. B. { name: "ABAP.md", folder: false }
   * @param sFolderPath Pfad des Ordners, in dem der Eintrag liegt ("" = Notizen-Ordner)
   */
  toNote(oEntry: NoteEntryType, sFolderPath: string): NoteType {
    const sName = oEntry.name;
    const sPath = sFolderPath ? `${sFolderPath}/${sName}` : sName;

    // Ordner: keine Endung, keine Vorschau
    if (oEntry.folder) {
      return {
        name: sName,
        path: sPath,
        folder: true,
        title: sName,
        extension: "",
        previewType: "",
        previewable: false,
      };
    }

    const nDot = sName.lastIndexOf(".");
    const sExtension = nDot > 0 ? sName.substring(nDot + 1).toLowerCase() : "";
    const sPreviewType = getPreviewType(sExtension);
    return {
      name: sName,
      path: sPath,
      folder: false,
      title: nDot > 0 ? sName.substring(0, nDot) : sName,
      extension: sExtension,
      previewType: sPreviewType,
      previewable: sPreviewType !== "",
    };
  },
};
