import FormatterController from "./FormatterController";
import JSONModel from "sap/ui/model/json/JSONModel";
import Filter from "sap/ui/model/Filter";
import FilterOperator from "sap/ui/model/FilterOperator";
import ListBinding from "sap/ui/model/ListBinding";
import Table from "sap/m/Table";
import { URLHelper } from "sap/m/library";
import Event from "sap/ui/base/Event";
import ManagedObject from "sap/ui/base/ManagedObject";
import HTML from "sap/ui/core/HTML";
import { ListBase$UpdateFinishedEvent } from "sap/m/ListBase";
import { Route$PatternMatchedEvent } from "sap/ui/core/routing/Route";
import oModels from "../model/models";
import { NoteType } from "../model/NoteType";
import { HttpError } from "../service/NotesService";

/**
 * Ein Link im Pfad-Navigator (Breadcrumbs)
 */
type BreadcrumbType = {
  /** angezeigter Text, z. B. "Images" */
  text: string;
  /** Ziel-Ordner, z. B. "Images" ("" = Notizen-Ordner) */
  path: string;
};

/**
 * @namespace org.hperlickNotes.controller
 */
export default class Main extends FormatterController {
  /**
   * Controller onInit function
   */
  public onInit(): void {
    const oViewModel = new JSONModel({
      busy: false,
      error: "",
      path: "",
      breadcrumbs: [] as BreadcrumbType[],
      currentFolder: "",
      notes: [] as NoteType[],
      count: 0,
      search: "",
      extension: "",
      extensions: [],
      preview: {
        name: "",
        path: "",
        type: "",
        text: "",
        url: "",
        error: "",
        busy: false,
      },
    });
    this.setModel(oViewModel, "ViewModel");

    this.getRouter()
      .getRoute("Main")
      .attachPatternMatched(this._onPatternMatched, this);
  }

  /**
   * Beim Betreten des Views bzw. beim Wechsel des Ordners:
   * Ordnerpfad aus der URL lesen (z. B. "#/Images/2025") und den Inhalt laden.
   */
  private _onPatternMatched(oEvent: Route$PatternMatchedEvent): void {
    const oArgs = (oEvent.getParameter("arguments") || {}) as Record<
      string,
      string | undefined
    >;
    // "/" am Anfang/Ende und doppelte "/" entfernen
    const sPath = (oArgs["path*"] || "")
      .split("/")
      .filter((sPart) => !!sPart)
      .join("/");

    const oViewModel = this._getViewModel();
    oViewModel.setProperty("/path", sPath);
    oViewModel.setProperty("/breadcrumbs", this._buildBreadcrumbs(sPath));
    oViewModel.setProperty(
      "/currentFolder",
      sPath
        ? sPath.substring(sPath.lastIndexOf("/") + 1)
        : this.getI18nText("notes.rootFolder")
    );

    // Neuer Ordner -> Suche und Typfilter zurücksetzen
    oViewModel.setProperty("/search", "");
    oViewModel.setProperty("/extension", "");

    void this._loadNotes();
  }

  private _getViewModel(): JSONModel {
    return this.getModel("ViewModel") as JSONModel;
  }

  /**
   * Links für den Pfad-Navigator: alle übergeordneten Ordner (ohne den aktuellen).
   * "Images/2025/Mai" -> Notizen, Images, 2025
   */
  private _buildBreadcrumbs(sPath: string): BreadcrumbType[] {
    if (!sPath) {
      return [];
    }
    const aParts = sPath.split("/");
    const aCrumbs: BreadcrumbType[] = [
      { text: this.getI18nText("notes.rootFolder"), path: "" },
    ];
    for (let i = 0; i < aParts.length - 1; i++) {
      aCrumbs.push({
        text: aParts[i],
        path: aParts.slice(0, i + 1).join("/"),
      });
    }
    return aCrumbs;
  }

  /**
   * Lädt den Inhalt des aktuellen Ordners vom Backend in das ViewModel.
   */
  private async _loadNotes(): Promise<void> {
    const oViewModel = this._getViewModel();
    const sPath = oViewModel.getProperty("/path") as string;
    oViewModel.setProperty("/busy", true);
    oViewModel.setProperty("/error", "");
    try {
      const aEntries = await this.getOwner()
        .getNotesService()
        .getEntries(sPath);
      const aNotes = aEntries.map((oEntry) => oModels.toNote(oEntry, sPath));
      oViewModel.setProperty("/notes", aNotes);
      oViewModel.setProperty("/extensions", this._buildExtensionItems(aNotes));

      // Gewählter Dateityp existiert nicht mehr -> Filter zurücksetzen
      const sExtension = oViewModel.getProperty("/extension") as string;
      if (sExtension && !aNotes.some((oN) => oN.extension === sExtension)) {
        oViewModel.setProperty("/extension", "");
      }
    } catch (oError) {
      oViewModel.setProperty("/notes", []);
      oViewModel.setProperty("/extensions", this._buildExtensionItems([]));
      oViewModel.setProperty(
        "/error",
        oError instanceof HttpError && oError.status === 404
          ? this.getI18nText("message.folderNotFound")
          : this.getI18nText("message.loadError", (oError as Error).message)
      );
    } finally {
      oViewModel.setProperty("/busy", false);
      this._applyFilters();
    }
  }

  /**
   * Einträge für die Auswahl "Dateityp": "Alle" + jede vorkommende Endung (nur Dateien).
   */
  private _buildExtensionItems(
    aNotes: NoteType[]
  ): { key: string; text: string }[] {
    const aExtensions = [
      ...new Set(aNotes.filter((oN) => !oN.folder).map((oN) => oN.extension)),
    ]
      .filter((sExt) => !!sExt)
      .sort();
    return [
      { key: "", text: this.getI18nText("filter.allTypes") },
      ...aExtensions.map((sExt) => ({ key: sExt, text: `.${sExt}` })),
    ];
  }

  /**
   * Wendet Suche und Dateityp-Filter auf die Tabelle an.
   * Ordner bleiben beim Dateityp-Filter sichtbar, die Suche gilt auch für Ordner.
   */
  private _applyFilters(): void {
    const oViewModel = this._getViewModel();
    const sSearch = (
      (oViewModel.getProperty("/search") as string) || ""
    ).trim();
    const sExtension = oViewModel.getProperty("/extension") as string;

    const aFilters: Filter[] = [];
    if (sSearch) {
      aFilters.push(
        new Filter({
          path: "name",
          operator: FilterOperator.Contains,
          value1: sSearch,
          caseSensitive: false,
        })
      );
    }
    if (sExtension) {
      aFilters.push(
        new Filter({
          filters: [
            new Filter("folder", FilterOperator.EQ, true),
            new Filter("extension", FilterOperator.EQ, sExtension),
          ],
          and: false,
        })
      );
    }

    const oTable = this.byId("notesTable") as Table;
    const oBinding = oTable.getBinding("items") as ListBinding;
    oBinding.filter(
      aFilters.length ? new Filter({ filters: aFilters, and: true }) : []
    );
  }

  /**
   * Öffnet einen Ordner (ändert die URL, dadurch funktioniert auch "Zurück" im Browser).
   * @param sPath Ordnerpfad, "" = Notizen-Ordner
   */
  private _navToFolder(sPath: string): void {
    this.getRouter().navTo("Main", sPath ? { "path*": sPath } : {});
  }

  public onRefreshPress(): void {
    void this._loadNotes();
  }

  public onSearch(): void {
    this._applyFilters();
  }

  public onExtensionChange(): void {
    this._applyFilters();
  }

  /**
   * Klick auf einen Link im Pfad-Navigator.
   */
  public onBreadcrumbPress(oEvent: Event): void {
    const oSource = oEvent.getSource() as ManagedObject;
    const oCrumb = oSource
      .getBindingContext("ViewModel")
      .getObject() as BreadcrumbType;
    this._navToFolder(oCrumb.path);
  }

  /**
   * Anzahl der angezeigten Einträge für den Tabellentitel merken.
   */
  public onTableUpdateFinished(oEvent: ListBase$UpdateFinishedEvent): void {
    this._getViewModel().setProperty("/count", oEvent.getParameter("total"));
  }

  /**
   * Klick auf eine Zeile: Ordner öffnen, Textdateien in der Vorschau öffnen,
   * andere Dateien herunterladen.
   */
  public onNotePress(oEvent: Event): void {
    const oNote = this._getNoteFromEvent(oEvent);
    if (oNote.folder) {
      this._navToFolder(oNote.path);
    } else if (oNote.previewable) {
      void this._openPreview(oNote);
    } else {
      this._download(oNote.path);
    }
  }

  public onPreviewPress(oEvent: Event): void {
    void this._openPreview(this._getNoteFromEvent(oEvent));
  }

  public onDownloadPress(oEvent: Event): void {
    this._download(this._getNoteFromEvent(oEvent).path);
  }

  /**
   * @ui5ignore Verwendung in Fragment PreviewDialog
   */
  public onPreviewDownloadPress(): void {
    this._download(this._getViewModel().getProperty("/preview/path") as string);
  }

  /**
   * @ui5ignore Verwendung in Fragment PreviewDialog
   */
  public onPreviewClose(): void {
    void this.closeDialog("PreviewDialog");
  }

  /**
   * Nach dem Schließen (auch per Esc): URL leeren -> Bild/Audio/Iframe verschwinden,
   * die Wiedergabe stoppt.
   * @ui5ignore Verwendung in Fragment PreviewDialog
   */
  public onPreviewAfterClose(): void {
    this._getViewModel().setProperty("/preview/url", "");
  }

  /**
   * Bild oder Audio konnte nicht geladen bzw. abgespielt werden.
   * @ui5ignore Verwendung in Fragment PreviewDialog
   */
  public onPreviewMediaError(): void {
    this._getViewModel().setProperty(
      "/preview/error",
      this.getI18nText("message.previewUnsupported")
    );
  }

  /**
   * Nach dem Rendern des Audio-Players: auf Ladefehler reagieren
   * (z. B. Format, das der Browser nicht abspielen kann).
   * @ui5ignore Verwendung in Fragment PreviewDialog
   */
  public onPreviewAudioRendered(oEvent: Event): void {
    const oHtml = oEvent.getSource() as HTML;
    const oAudio = oHtml.getDomRef();
    if (oAudio instanceof HTMLAudioElement) {
      oAudio.addEventListener("error", () => this.onPreviewMediaError());
    }
  }

  private _getNoteFromEvent(oEvent: Event): NoteType {
    const oSource = oEvent.getSource() as ManagedObject;
    return oSource.getBindingContext("ViewModel").getObject() as NoteType;
  }

  /**
   * Öffnet die Vorschau.
   * Text: Inhalt laden und anzeigen. Bild/Audio/Iframe: nur die URL setzen, den Rest macht der Browser.
   */
  private async _openPreview(oNote: NoteType): Promise<void> {
    const oViewModel = this._getViewModel();
    const bText = oNote.previewType === "text";
    oViewModel.setProperty("/preview", {
      name: oNote.name,
      path: oNote.path,
      type: oNote.previewType,
      text: "",
      url: bText
        ? ""
        : this.getOwner().getNotesService().getInlineUrl(oNote.path),
      error: "",
      busy: bText,
    });
    await this.openDialog("PreviewDialog");
    if (!bText) {
      return;
    }
    try {
      const sText = await this.getOwner()
        .getNotesService()
        .getNoteText(oNote.path);
      oViewModel.setProperty("/preview/text", sText);
    } catch (oError) {
      oViewModel.setProperty(
        "/preview/text",
        this.getI18nText("message.previewError", (oError as Error).message)
      );
    } finally {
      oViewModel.setProperty("/preview/busy", false);
    }
  }

  /**
   * Startet den Download (Backend liefert "Content-Disposition: attachment",
   * die Seite bleibt also stehen).
   * @param sPath relativer Dateipfad, z. B. "Images/bild.png"
   */
  private _download(sPath: string): void {
    URLHelper.redirect(
      this.getOwner().getNotesService().getDownloadUrl(sPath),
      false
    );
  }
}
