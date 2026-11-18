SELECT mara~matnr, makt~maktx
  FROM mara
  JOIN makt
    ON mara~matnr = makt~matnr
  WHERE ean11 = '978875'
  INTO TABLE @DATA(t_productdata).




Tabellen-Definition:
 
Tabelle MARA:
  Allgemeine Artikeldaten
Felder:
  MANDT - (key) Mandant
  MATNR - (key) Artikelnummer
  EAN11 - Europäische Artikel Nummer / = ISBN
 
----
 
Tabelle MAKT:
  Artikelkurztexte
Felder:
  MANDT - (key) Mandant
  MATNR - (key) Artikelnummer
  SPRAS - (key) Sprachenschlüssel (D für Deutsch)
  MAKTX - Artikelkurztext
  MAKTG - Artikelkurztext in Großschreibung für Matchcodes
