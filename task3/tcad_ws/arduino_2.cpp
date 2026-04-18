// C++ code
//
#include <Adafruit_LiquidCrystal.h>
#include <SoftwareSerial.h>
#include <string.h>

Adafruit_LiquidCrystal lcd_1(0);

SoftwareSerial UART(2,3);

String chosen_value;

const char* options[] = {
  "Rock",
  "Paper",
  "Scissors"
};

void setup()
{
  lcd_1.begin(16, 2);

  lcd_1.print("None Chosen");
  
  UART.begin(4800);
}

void loop()
{
  if (UART.available()) {
    while (UART.available()) UART.read();
    
    lcd_1.clear();
    lcd_1.setCursor(0, 0);
    lcd_1.print("I pick");
    lcd_1.setCursor(0, 1);
    int choice = random(0,3);
    chosen_value = options[choice];
    lcd_1.print(chosen_value);
    UART.write(chosen_value[0]);
  }
}