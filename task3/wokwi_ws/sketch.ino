const float GAMMA = 0.7;
const float RL10 = 50;

const int LED_PIN = 12;

void setup() {
  // put your setup code here, to run once:
  pinMode(LED_PIN, OUTPUT);
  Serial.begin(115200);
}

void loop() {
  // put your main code here, to run repeatedly:
  int analogValue = analogRead(A0);
  // float voltage = analogValue / 1024. * 5;
  // float resistance = 2000 * voltage / (1 - voltage / 5);
  // float lux = pow(RL10 * 1e3 * pow(10, GAMMA) / resistance, (1 / GAMMA));
  int brightness = map(analogValue, 0, 1023, 0, 255);

  analogWrite(LED_PIN, brightness);
  Serial.println("Set brightness of LED to "+String(brightness));
}
