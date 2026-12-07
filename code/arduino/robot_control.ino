/*
 * AgroVision Bot - Arduino Uno idarəetmə kodu
 * -------------------------------------------------
 * Iki DC mühərrik (L298N sürücü) və bir servo motor idarə olunur.
 * Raspberry Pi-dən Serial (USB) vasitəsilə əmr qəbul edilir.
 *
 * Əmrlər:
 *   F - irəli hərəkət
 *   B - geriyə hərəkət
 *   L - sola dön
 *   R - sağa dön
 *   S - dayan
 *   C<angle> - kameranın baxış bucağını dəyiş (məs. C45)
 *
 * Qoşulma (L298N):
 *   ENA -> pin 5  (sol motor PWM)
 *   IN1 -> pin 2
 *   IN2 -> pin 3
 *   ENB -> pin 6  (sağ motor PWM)
 *   IN3 -> pin 4
 *   IN4 -> pin 7
 *   Servo -> pin 9
 */

#include <Servo.h>

// Motor pinləri
const int ENA = 5;
const int IN1 = 2;
const int IN2 = 3;
const int ENB = 6;
const int IN3 = 4;
const int IN4 = 7;

// Servo pini
const int SERVO_PIN = 9;

// Sürət (0-255)
const int SPEED = 180;

Servo cameraServo;
int servoAngle = 90;

void setup() {
  Serial.begin(9600);

  pinMode(ENA, OUTPUT);
  pinMode(IN1, OUTPUT);
  pinMode(IN2, OUTPUT);
  pinMode(ENB, OUTPUT);
  pinMode(IN3, OUTPUT);
  pinMode(IN4, OUTPUT);

  cameraServo.attach(SERVO_PIN);
  cameraServo.write(servoAngle);

  stopMotors();
  Serial.println("AgroVision Bot hazirdir");
}

void loop() {
  if (Serial.available() > 0) {
    String cmd = Serial.readStringUntil('\n');
    cmd.trim();
    if (cmd.length() > 0) {
      handleCommand(cmd);
    }
  }
}

void handleCommand(String cmd) {
  char c = cmd.charAt(0);
  switch (c) {
    case 'F': moveForward();  break;
    case 'B': moveBackward(); break;
    case 'L': turnLeft();     break;
    case 'R': turnRight();    break;
    case 'S': stopMotors();   break;
    case 'C':
      setServo(cmd.substring(1).toInt());
      break;
    default:
      Serial.println("Namolum emr");
      break;
  }
}

// --- Motor funksiyaları ---

void moveForward() {
  digitalWrite(IN1, HIGH);
  digitalWrite(IN2, LOW);
  digitalWrite(IN3, HIGH);
  digitalWrite(IN4, LOW);
  analogWrite(ENA, SPEED);
  analogWrite(ENB, SPEED);
  Serial.println("Ireli");
}

void moveBackward() {
  digitalWrite(IN1, LOW);
  digitalWrite(IN2, HIGH);
  digitalWrite(IN3, LOW);
  digitalWrite(IN4, HIGH);
  analogWrite(ENA, SPEED);
  analogWrite(ENB, SPEED);
  Serial.println("Geri");
}

void turnLeft() {
  digitalWrite(IN1, LOW);
  digitalWrite(IN2, HIGH);
  digitalWrite(IN3, HIGH);
  digitalWrite(IN4, LOW);
  analogWrite(ENA, SPEED);
  analogWrite(ENB, SPEED);
  Serial.println("Sol");
}

void turnRight() {
  digitalWrite(IN1, HIGH);
  digitalWrite(IN2, LOW);
  digitalWrite(IN3, LOW);
  digitalWrite(IN4, HIGH);
  analogWrite(ENA, SPEED);
  analogWrite(ENB, SPEED);
  Serial.println("Sag");
}

void stopMotors() {
  digitalWrite(IN1, LOW);
  digitalWrite(IN2, LOW);
  digitalWrite(IN3, LOW);
  digitalWrite(IN4, LOW);
  analogWrite(ENA, 0);
  analogWrite(ENB, 0);
  Serial.println("Dayan");
}

// --- Servo funksiyası ---

void setServo(int angle) {
  if (angle < 0) angle = 0;
  if (angle > 180) angle = 180;
  servoAngle = angle;
  cameraServo.write(servoAngle);
  Serial.print("Servo: ");
  Serial.println(servoAngle);
}
