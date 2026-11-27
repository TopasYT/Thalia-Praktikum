/**
 * Art der Vorschau: Text, Bild, Audio, Iframe (HTML/JS/CSS) oder keine ("")
 */
export type PreviewType = "text" | "image" | "audio" | "frame" | "";

/**
 * Ein Eintrag (Datei oder Ordner) in der Liste
 */
export type NoteType = {
  /** vollständiger Name, z. B. "ABAP.md" oder "Audios" */
  name: string;
  /** relativer Pfad ab dem Notizen-Ordner, z. B. "Images/bild.png" oder "Images" */
  path: string;
  /** true bei Ordnern */
  folder: boolean;
  /** Name ohne Endung, z. B. "ABAP" (bei Ordnern und HTML/JS/CSS der volle Name) */
  title: string;
  /** Endung in Kleinbuchstaben ohne Punkt, z. B. "md" ("" wenn keine oder bei Ordnern) */
  extension: string;
  /** Art der Vorschau ("" = keine Vorschau möglich) */
  previewType: PreviewType;
  /** true, wenn es eine Vorschau gibt (Text, Bild, Audio oder Iframe) */
  previewable: boolean;
};
