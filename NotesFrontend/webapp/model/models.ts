import JSONModel from "sap/ui/model/json/JSONModel";
import Device from "sap/ui/Device";
import { NoteType } from "./NoteType";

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
   * Wandelt einen Dateinamen in einen Listeneintrag um.
   * @param sName Dateiname, z. B. "ABAP.md"
   */
  toNote(sName: string): NoteType {
    const nDot = sName.lastIndexOf(".");
    const sExtension = nDot > 0 ? sName.substring(nDot + 1).toLowerCase() : "";
    return {
      name: sName,
      title: nDot > 0 ? sName.substring(0, nDot) : sName,
      extension: sExtension,
      previewable: A_TEXT_EXTENSIONS.includes(sExtension),
    };
  },
};
