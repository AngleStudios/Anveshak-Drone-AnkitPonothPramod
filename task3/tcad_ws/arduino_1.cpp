// C++ code
//
#include <Adafruit_LiquidCrystal.h>
#include <SoftwareSerial.h>
#include <string.h>

const int ROCK_PIN = 4;
const int PAPER_PIN = 7;
const int SCISSORS_PIN = 8;

SoftwareSerial UART(2,3);

Adafruit_LiquidCrystal lcd_1(0);

String current_choice = "None";

bool prev_rock = HIGH;
bool prev_paper = HIGH;
bool prev_scissors = HIGH;

void setup()
{
  pinMode(LED_BUILTIN, OUTPUT);
  pinMode(ROCK_PIN, INPUT_PULLUP);
  pinMode(PAPER_PIN, INPUT_PULLUP);
  pinMode(SCISSORS_PIN, INPUT_PULLUP);
  
  lcd_1.begin(16, 2);

  lcd_1.print("Pick R/P/S");
  
  UART.begin(4800);
  Serial.begin(9600);
}

void loop()
{
  if (UART.available()) {
    char opp_choice = UART.read();
    char your_choice = current_choice[0];
    String win_lose_draw;
    if (opp_choice == 'R') {
      if (your_choice == 'R') {
        win_lose_draw = "Draw";
      }
      else if (your_choice == 'P') {
        win_lose_draw = "Win";
      }
      else if (your_choice == 'S') {
        win_lose_draw = "Lose";
      }
    }

    else if (opp_choice == 'P') {
      if (your_choice == 'R') {
        win_lose_draw = "Lose";
      }
      else if (your_choice == 'P') {
        win_lose_draw = "Draw";
      }
      else if (your_choice == 'S') {
        win_lose_draw = "Win";
      }
    }

    else if (opp_choice == 'S') {
      if (your_choice == 'R') {
        win_lose_draw = "Win";
      }
      else if (your_choice == 'P') {
        win_lose_draw = "Lose";
      }
      else if (your_choice == 'S') {
        win_lose_draw = "Draw";
      }
    }
    Serial.print(win_lose_draw+'\n');
  }
  
  
  int state_rock = digitalRead(ROCK_PIN);
  int state_paper = digitalRead(PAPER_PIN);
  int state_scissors = digitalRead(SCISSORS_PIN);
  
  String current_choice_new = "";
  
  if(state_rock == LOW && prev_rock == HIGH){
    current_choice_new = "Rock";
  }
  if(state_paper == LOW && prev_paper == HIGH){
    current_choice_new = "Paper";
  }
  if(state_scissors == LOW && prev_scissors == HIGH){
    current_choice_new = "Scissors";
  }
  
  prev_rock = state_rock;
  prev_paper = state_paper;
  prev_scissors = state_scissors;
 
  if(current_choice_new!=""){
    lcd_1.clear();
    lcd_1.setCursor(0, 0);
    lcd_1.print("You picked");
    lcd_1.setCursor(0, 1);
    lcd_1.print(current_choice_new);
    current_choice = current_choice_new;
    UART.write(current_choice_new[0]);
  }
}