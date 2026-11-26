import FormatterController from "./FormatterController";
import JSONModel from "sap/ui/model/json/JSONModel";
import Filter from "sap/ui/model/Filter";
import FilterOperator from "sap/ui/model/FilterOperator";
import ListBinding from "sap/ui/model/ListBinding";
import Table from "sap/m/Table";
import { URLHelper } from "sap/m/library";
import Event from "sap/ui/base/Event";
import ManagedObject from "sap/ui/base/ManagedObject";
import { ListBase$UpdateFinishedEvent } from "sap/m/ListBase";
import oModels from "../model/models";
import { NoteType } from "../model/NoteType";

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
      notes: [] as NoteType[],
      count: 0,
      search: "",
      extension: "",
      extensions: [],
      preview: {
        name: "",
        text: "",
        busy: false,
      },
    });
    this.setModel(oViewModel, "ViewModel");

    this.getRouter()
      .getRoute("Main")
      .attachPatternMatched(this._onPatternMatched, this);
  }

  /**
   * Beim Betreten des Views die Notizen laden.
   */
  private _onPatternMatched(): void {
    void this._loadNotes();
  }

  private _getViewModel(): JSONModel {
    return this.getModel("ViewModel") as JSONModel;
  }

  /**
   * Lädt die Liste der Notizen vom Backend in das ViewModel.
   */
  private async _loadNotes(): Promise<void> {
    const oViewModel = this._getViewModel();
    oViewModel.setProperty("/busy", true);
    oViewModel.setProperty("/error", "");
    try {
      const aNames = await this.getOwner().getNotesService().getNoteNames();
      const aNotes = aNames.map((sName) => oModels.toNote(sName));
      oViewModel.setProperty("/notes", aNotes);
      oViewModel.setProperty("/extensions", this._buildExtensionItems(aNotes));

      // Gewählter Dateityp existiert nicht mehr -> Filter zurücksetzen
      const sExtension = oViewModel.getProperty("/extension") as string;
      if (sExtension && !aNotes.some((oN) => oN.extension === sExtension)) {
        oViewModel.setProperty("/extension", "");
      }
    } catch (oError) {
      oViewModel.setProperty("/notes", []);
      oViewModel.setProperty(
        "/error",
        this.getI18nText("message.loadError", (oError as Error).message)
      );
    } finally {
      oViewModel.setProperty("/busy", false);
      this._applyFilters();
    }
  }

  /**
   * Einträge für die Auswahl "Dateityp": "Alle" + jede vorkommende Endung.
   */
  private _buildExtensionItems(
    aNotes: NoteType[]
  ): { key: string; text: string }[] {
    const aExtensions = [...new Set(aNotes.map((oN) => oN.extension))]
      .filter((sExt) => !!sExt)
      .sort();
    return [
      { key: "", text: this.getI18nText("filter.allTypes") },
      ...aExtensions.map((sExt) => ({ key: sExt, text: `.${sExt}` })),
    ];
  }

  /**
   * Wendet Suche und Dateityp-Filter auf die Tabelle an.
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
      aFilters.push(new Filter("extension", FilterOperator.EQ, sExtension));
    }

    const oTable = this.byId("notesTable") as Table;
    const oBinding = oTable.getBinding("items") as ListBinding;
    oBinding.filter(
      aFilters.length ? new Filter({ filters: aFilters, and: true }) : []
    );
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
   * Anzahl der angezeigten Einträge für den Tabellentitel merken.
   */
  public onTableUpdateFinished(oEvent: ListBase$UpdateFinishedEvent): void {
    this._getViewModel().setProperty("/count", oEvent.getParameter("total"));
  }

  /**
   * Klick auf eine Zeile: Textdateien in der Vorschau öffnen, andere herunterladen.
   */
  public onNotePress(oEvent: Event): void {
    const oNote = this._getNoteFromEvent(oEvent);
    if (oNote.previewable) {
      void this._openPreview(oNote);
    } else {
      this._download(oNote.name);
    }
  }

  public onPreviewPress(oEvent: Event): void {
    void this._openPreview(this._getNoteFromEvent(oEvent));
  }

  public onDownloadPress(oEvent: Event): void {
    this._download(this._getNoteFromEvent(oEvent).name);
  }

  /**
   * @ui5ignore Verwendung in Fragment PreviewDialog
   */
  public onPreviewDownloadPress(): void {
    this._download(this._getViewModel().getProperty("/preview/name") as string);
  }

  /**
   * @ui5ignore Verwendung in Fragment PreviewDialog
   */
  public onPreviewClose(): void {
    void this.closeDialog("PreviewDialog");
  }

  private _getNoteFromEvent(oEvent: Event): NoteType {
    const oSource = oEvent.getSource() as ManagedObject;
    return oSource.getBindingContext("ViewModel").getObject() as NoteType;
  }

  /**
   * Öffnet die Vorschau und lädt den Dateiinhalt.
   */
  private async _openPreview(oNote: NoteType): Promise<void> {
    const oViewModel = this._getViewModel();
    oViewModel.setProperty("/preview", {
      name: oNote.name,
      text: "",
      busy: true,
    });
    await this.openDialog("PreviewDialog");
    try {
      const sText = await this.getOwner()
        .getNotesService()
        .getNoteText(oNote.name);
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
   */
  private _download(sName: string): void {
    URLHelper.redirect(
      this.getOwner().getNotesService().getDownloadUrl(sName),
      false
    );
  }
}
