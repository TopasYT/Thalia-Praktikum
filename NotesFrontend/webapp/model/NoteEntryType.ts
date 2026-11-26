/**
 * Ein Eintrag, wie ihn das Backend liefert (GET /api/notes)
 */
export type NoteEntryType = {
  /** Datei- oder Ordnername, z. B. "ABAP.md" oder "Audios" */
  name: string;
  /** true bei Ordnern */
  folder: boolean;
};
