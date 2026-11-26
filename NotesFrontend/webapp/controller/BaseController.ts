import ResourceBundle from "sap/base/i18n/ResourceBundle";
import Dialog from "sap/m/Dialog";
import Control from "sap/ui/core/Control";
import Fragment from "sap/ui/core/Fragment";
import Model from "sap/ui/model/Model";
import ResourceModel from "sap/ui/model/resource/ResourceModel";
import Owner from "../Component";
import { OpenDialogContextType } from "../model/OpenDialogContextType";
import Router from "sap/ui/core/routing/Router";
import Controller from "sap/ui/core/mvc/Controller";
import View from "sap/ui/core/mvc/View";

/**
 * @namespace org.hperlickNotes.controller
 */
export default class BaseController extends Controller {
  /**
   * Map der geladenen Dialoge
   */
  private _oFloatables = new Map<string, Control>();

  private _sDialogType = "Dialog";

  /**
   * Liefert Owner component zurück
   * @returns {Owner}
   */
  public getOwner(): Owner {
    return this.getOwnerComponent() as Owner;
  }

  /**
   * Liest Res Bundle des i18n models
   * @returns {ResourceBundle}
   */
  public getResBundle(): ResourceBundle {
    const oModel = this.getOwner().getModel("i18n") as ResourceModel;
    return oModel.getResourceBundle() as ResourceBundle;
  }

  /**
   * Gibt einen i18n-Text zurück.
   *
   * @param {string} sKey Schlüssel zum Text
   * @param {...*} [aArgs] Liste an Parametern für die Platzhalter im i18n-Text
   *
   * @returns {string} Text
   */
  public getI18nText(sKey: string, ...aArgs: unknown[]): string {
    const oResourceBundle = this.getResBundle();

    if (oResourceBundle.hasText(sKey)) {
      return oResourceBundle.getText(sKey, aArgs) as string;
    }

    return sKey;
  }

  /**
   * Setzt oder entfernt den Busy-Indicator für die gesamte App.
   *
   * @param {boolean} bState Zustand
   */
  public setBusy(bState: boolean): void {
    this.getOwner().setBusy(bState);
  }

  /**
   * Gibt den Router für die View-Navigation zurück.
   *
   * @returns {sap.ui.core.routing.Router} Router
   */
  public getRouter(): Router {
    return this.getOwner().getRouter();
  }

  /**
   * Dialog öffnen und Dialog als Objekt zurück geben
   * @param {string} sDialogName Name des Dialogs
   * @param {OpenDialogContextType} Context
   * @returns {sap.m.Dialog} Dialog-Objekt
   */
  public async openDialog(
    sDialogName: string,
    {
      oContext = undefined,
      sContextModelName = undefined,
    }: OpenDialogContextType = {}
  ): Promise<Dialog> {
    const oDialog = await this.getDialog(sDialogName);

    if (oContext) {
      oDialog.setBindingContext(oContext, sContextModelName);
    }

    oDialog.open();
    return oDialog;
  }

  /**
   * Schließt den jeweiligen Dialog und gibt diesen als Objekt zurück
   * @param {string} sDialogName
   * @returns {Promise<sap.m.Dialog>}
   */
  public async closeDialog(sDialogName: string): Promise<Dialog> {
    const oDialog = await this.getDialog(sDialogName);
    oDialog.close();
    return oDialog;
  }

  /**
   * @param {string} sDialogName
   * @returns {Promise<sap.m.Dialog>}
   */
  public getDialog(sDialogName: string): Promise<Dialog> {
    return this._getFragment(sDialogName, this._sDialogType) as Promise<Dialog>;
  }

  /**
   * Lädt ein Fragment beim ersten Aufruf und merkt es sich.
   * @param {string} sName
   * @param {string} sType
   */
  private async _getFragment(
    sName: string,
    sType = this._sDialogType
  ): Promise<Control> {
    const sFragmentName = `${sName}-${sType}`;
    const oFragment = this._oFloatables.get(sFragmentName);
    return oFragment || (await this._initFragment(sName, sType));
  }

  /**
   * @param {string} sName
   * @param {string} sType
   */
  private async _initFragment(sName: string, sType: string): Promise<Control> {
    const sNamespace = this.getOwner().getManifestEntry("sap.app").id as string;
    const oView = this.getView();
    const sFolder = sType === this._sDialogType ? "dialog" : "";

    const oFragment = (await Fragment.load({
      id: oView.getId(),
      name: `${sNamespace}.view.fragment.${sFolder}.${sName}`,
      controller: this,
    })) as Control;

    this._oFloatables.set(`${sName}-${sType}`, oFragment);
    oView.addDependent(oFragment);

    return oFragment;
  }

  /**
   * Gibt das zum Namen passende Modell zurück.
   *
   * @param {String} sName Name des Modells
   * @returns {sap.ui.model.Model} Modell
   */
  public getModel(sName: string): Model {
    return this.getView().getModel(sName) || this.getOwner().getModel(sName);
  }

  /**
   * Setzt das gegebene Model ans view
   * @param {sap.ui.model.Model} oModel Das Model welches am View gesetzt werden soll
   * @param {string} [sName] Der Name unter dem man das Model ansprechen kann
   * @returns {sap.ui.core.mvc.View} Der View in dem das Model gesetzt wurde
   */
  public setModel(
    oModel: Model,
    sName: string,
    bGlobal: boolean = false
  ): Owner | View {
    return bGlobal
      ? this.getOwner().setModel(oModel, sName)
      : this.getView().setModel(oModel, sName);
  }
}
