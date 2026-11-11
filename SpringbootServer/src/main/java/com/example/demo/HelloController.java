package com.example.demo;

import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.RestController;

@RestController // Markiert die Klasse als REST-Endpunkt
public class HelloController {

  // Beantwortet GET-Anfragen unter der URL: http://localhost:8080/hello?name=Marc
  @GetMapping("/hello")
  public String sayHello(@RequestParam(value = "name", defaultValue = "Welt") String name) {
    return "Hallo " + name + "! Dein Spring Boot Webserver läuft erfolgreich.";
  }
}
