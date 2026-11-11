package com.example.demo;

import org.springframework.boot.SpringApplication;
import org.springframework.boot.autoconfigure.SpringBootApplication;

// Annotation, die Auto-Configuration und Component-Scanning aktiviert
@SpringBootApplication
public class DemoApplication {

  public static void main(String[] args) {
    // Startet den Webserver und die gesamte Applikation
    SpringApplication.run(DemoApplication.class, args);
  }
}
