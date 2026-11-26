import Theming from "sap/ui/core/Theming";

const S_THEME_LIGHT = "sap_horizon";
const S_THEME_DARK = "sap_horizon_dark";
const S_DARK_QUERY = "(prefers-color-scheme: dark)";

/**
 * Folgt der Hell-/Dunkel-Einstellung von Browser bzw. Betriebssystem.
 *
 * Das Start-Theme wählt bereits index.html (vor dem UI5-Bootstrap, damit nichts
 * aufblitzt). Diese Klasse sorgt dafür, dass bei einer Änderung der Systemeinstellung
 * zur Laufzeit ohne Reload umgeschaltet wird.
 */
export default class ThemeHandler {
  private _oMediaQuery: MediaQueryList | null = null;

  private readonly _fnOnChange = (oEvent: MediaQueryListEvent): void => {
    this.apply(oEvent.matches);
  };

  /**
   * Liefert das passende UI5-Theme zum Modus.
   * @param bDark true = Dunkelmodus
   */
  public static getThemeFor(bDark: boolean): string {
    return bDark ? S_THEME_DARK : S_THEME_LIGHT;
  }

  /**
   * Setzt das aktuelle Theme und meldet sich auf Änderungen der Systemeinstellung an.
   */
  public start(): void {
    if (!window.matchMedia) {
      return;
    }
    this._oMediaQuery = window.matchMedia(S_DARK_QUERY);
    this.apply(this._oMediaQuery.matches);
    this._oMediaQuery.addEventListener("change", this._fnOnChange);
  }

  /**
   * Meldet den Listener wieder ab.
   */
  public stop(): void {
    this._oMediaQuery?.removeEventListener("change", this._fnOnChange);
    this._oMediaQuery = null;
  }

  /**
   * Schaltet das Theme um, falls es nicht schon aktiv ist.
   * @param bDark true = Dunkelmodus
   */
  public apply(bDark: boolean): void {
    const sTheme = ThemeHandler.getThemeFor(bDark);
    if (Theming.getTheme() !== sTheme) {
      Theming.setTheme(sTheme);
    }
  }
}
