#include <SoftwareSerial.h>
#include <Wire.h>
#include <Adafruit_GFX.h>
#include <Adafruit_SSD1306.h>

SoftwareSerial BT(10, 11); // RX, TX HC-05

#define SCREEN_WIDTH 128
#define SCREEN_HEIGHT 64
Adafruit_SSD1306 display(SCREEN_WIDTH, SCREEN_HEIGHT, &Wire, -1);

#define LED1 2
#define LED2 3
#define LED3 4

String inputString = "";
bool stringComplete = false;

void setup() {
  Serial.begin(9600);
  BT.begin(9600);

  pinMode(LED1, OUTPUT);
  pinMode(LED2, OUTPUT);
  pinMode(LED3, OUTPUT);

  display.begin(SSD1306_SWITCHCAPVCC, 0x3C);
  display.clearDisplay();
  display.setTextSize(1);
  display.setTextColor(SSD1306_WHITE);
  display.setCursor(0, 0);
  display.println("Waiting data...");
  display.display();
}

void loop() {
  while (BT.available()) {
    char inChar = (char)BT.read();
    if (inChar == '\n') {
      stringComplete = true;
    } else {
      inputString += inChar;
    }
  }

  if (stringComplete) {
    Serial.print("Data diterima: ");
    Serial.println(inputString);

    int sep = inputString.indexOf(':');
    if (sep > 0) {
      String kategori = inputString.substring(0, sep);
      int jarak = inputString.substring(sep + 1).toInt();

      // Reset LED
      digitalWrite(LED1, LOW);
      digitalWrite(LED2, LOW);
      digitalWrite(LED3, LOW);

      // Tampilkan ke OLED
      display.clearDisplay();
      display.setTextSize(2);
      display.setCursor(0, 0);
      display.print("Jarak: ");
      display.println(jarak);

      display.setTextSize(1);
      display.setCursor(0, 40);

      if (kategori == "1") {
        digitalWrite(LED1, HIGH);
        display.println("Status: Menempel");
      } else if (kategori == "2") {
        digitalWrite(LED2, HIGH);
        display.println("Status: Dekat");
      } else if (kategori == "3") {
        digitalWrite(LED3, HIGH);
        display.println("Status: Jauh");
      } else {
        display.println("Status: Unknown");
      }
      display.display();
    }

    inputString = "";
    stringComplete = false;
  }
}
