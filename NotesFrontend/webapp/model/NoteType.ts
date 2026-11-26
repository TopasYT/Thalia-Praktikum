/**
 * Eine Notiz (Datei) in der Liste
 */
export type NoteType = {
  /** vollständiger Dateiname, z. B. "ABAP.md" */
  name: string;
  /** Name ohne Endung, z. B. "ABAP" */
  title: string;
  /** Endung in Kleinbuchstaben ohne Punkt, z. B. "md" ("" wenn keine) */
  extension: string;
  /** true, wenn der Inhalt als Text angezeigt werden kann */
  previewable: boolean;
};
