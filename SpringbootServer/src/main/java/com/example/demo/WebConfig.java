package com.example.demo;

import org.springframework.context.annotation.Configuration;
import org.springframework.web.servlet.config.annotation.ViewControllerRegistry;
import org.springframework.web.servlet.config.annotation.WebMvcConfigurer;

// Einstieg in die Notizen-App (OpenUI5, Build-Output unter static/notes/).
// Die App liegt bewusst in einem eigenen Unterordner, damit sie sich mit
// Minesweeper (static/minesweeper.*) keine Dateien und Pfade teilt.
@Configuration
public class WebConfig implements WebMvcConfigurer {

  @Override
  public void addViewControllers(ViewControllerRegistry registry) {
    // Startseite -> Notizen (auch Ziel des "zurück zu den Notizen"-Links in Minesweeper)
    registry.addRedirectViewController("/", "/notes/");
    // Ohne abschließenden "/" würden relative Pfade der App (resources/...) falsch aufgelöst
    registry.addRedirectViewController("/notes", "/notes/");
    // Spring liefert index.html nur im Wurzelordner automatisch aus, daher hier weiterleiten
    registry.addViewController("/notes/").setViewName("forward:/notes/index.html");
  }
}
