import { MetadataOptions } from "sap/ui/core/Component";
import UIComponent from "sap/ui/core/UIComponent";
import JSONModel from "sap/ui/model/json/JSONModel";
import oModels from "./model/models";
import NotesService from "./service/NotesService";
import ThemeHandler from "./util/ThemeHandler";

/**
 * @namespace org.hperlickNotes
 */
export default class Component extends UIComponent {
  /**
   * Konfiguration der App
   */
  public static metadata: MetadataOptions = {
    manifest: "json",
    interfaces: ["sap.ui.core.IAsyncContentCreation"],
  };

  private _oNotesService: NotesService;
  private _oThemeHandler: ThemeHandler;

  /**
   * Die Methode wird aufgerufen, wenn die Komponente initialisiert werden soll.
   */
  public init(): void {
    super.init();

    // Hell-/Dunkelmodus des Browsers folgen (Startwert setzt bereits index.html)
    this._oThemeHandler = new ThemeHandler();
    this._oThemeHandler.start();

    // Daten zur App
    this.setModel(
      new JSONModel({
        busy: false,
        busyIndicatorDelay: 0,
      }),
      "AppVM"
    );

    // Geräteinformationen
    this.setModel(oModels.createDeviceModel(), "DeviceVM");

    // Zentrale Service-Schicht für die REST-API (URL aus manifest.json > dataSources)
    const sNotesUri = this.getManifestObject().resolveUri(
      this.getManifestEntry("/sap.app/dataSources/notesApi/uri") as string
    );
    this._oNotesService = new NotesService(sNotesUri);

    // Routing starten
    this.getRouter().initialize();
  }

  /**
   * Räumt beim Beenden der Komponente den Theme-Listener ab.
   */
  public destroy(): void {
    this._oThemeHandler?.stop();
    super.destroy();
  }

  /**
   * Setzt oder entfernt den Busy-Indicator.
   *
   * @param {boolean} bBusy Status des Busy-Indicators
   */
  public setBusy(bBusy: boolean): void {
    const oAppModel = this.getModel("AppVM");
    if (!(oAppModel instanceof JSONModel))
      throw new Error("wrong app view model type");
    oAppModel.setProperty("/busy", bBusy);
  }

  /**
   * Gibt den Service für die Notizen-API zurück.
   */
  public getNotesService(): NotesService {
    return this._oNotesService;
  }
}
