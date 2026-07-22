/*
==========================================================
AI DRIVER SAFETY MONITORING SYSTEM

ESP32 DEVKIT CODE

Part 1

Features
---------
✓ WiFi
✓ MQTT
✓ DHT11
✓ MQ Gas Sensor
✓ Ultrasonic
✓ LEDs
✓ Buzzer

==========================================================
*/

#include <WiFi.h>
#include <PubSubClient.h>
#include <DHT.h>

//
// ==========================
// WiFi
// ==========================
//

const char* WIFI_SSID = "abc";
const char* WIFI_PASSWORD = "123456789";

//
// ==========================
// MQTT
// ==========================
//

const char* MQTT_BROKER = "broker.emqx.io";

const int MQTT_PORT = 1883;

const char* CLIENT_ID = "DriverSafetyESP32";

//
// ==========================
// MQTT Topics
// ==========================
//

const char* TOPIC_STATUS = "driver/status";

const char* TOPIC_EMERGENCY = "driver/emergency";

const char* TOPIC_TEMPERATURE = "driver/temperature";

const char* TOPIC_HUMIDITY = "driver/humidity";

const char* TOPIC_GAS = "driver/gas";

const char* TOPIC_DISTANCE = "driver/distance";

//
// ==========================
// Pins
// ==========================
//

// LEDs

#define GREEN_LED 16

#define YELLOW_LED 17

#define RED_LED 5

// Buzzer

#define BUZZER 23

// DHT11

#define DHT_PIN 4

#define DHT_TYPE DHT11

// MQ Sensor

#define MQ_PIN 34

// Ultrasonic

#define TRIG_PIN 18

#define ECHO_PIN 19

//
// ==========================
// Objects
// ==========================
//

WiFiClient espClient;

PubSubClient mqttClient(espClient);

DHT dht(DHT_PIN, DHT_TYPE);

//
// ==========================
// Variables
// ==========================
//

String driverStatus = "SAFE";

String previousStatus = "";

bool emergencyMode = false;

float temperature = 0;

float humidity = 0;

int gasValue = 0;

float distanceCM = 0;

unsigned long lastSensorPublish = 0;

const unsigned long SENSOR_INTERVAL = 1000;

unsigned long lastBlink = 0;

bool flashState = false;

//
// ==========================
// Function Prototypes
// ==========================
//

void connectWiFi();

void reconnectMQTT();

void mqttCallback(char* topic,
                  byte* payload,
                  unsigned int length);

void publishSensors();

void updateOutputs();

float readDistance();
//
// ==========================================================
// CONNECT TO WIFI
// ==========================================================
//

void connectWiFi()
{
    Serial.println();
    Serial.print("Connecting to WiFi");

    WiFi.mode(WIFI_STA);

    WiFi.begin(WIFI_SSID, WIFI_PASSWORD);

    while (WiFi.status() != WL_CONNECTED)
    {
        delay(500);
        Serial.print(".");
    }

    Serial.println();
    Serial.println("==================================");
    Serial.println("WiFi Connected");
    Serial.print("IP Address : ");
    Serial.println(WiFi.localIP());
    Serial.println("==================================");
}

//
// ==========================================================
// MQTT CALLBACK
// ==========================================================
//

void mqttCallback(char* topic,
                  byte* payload,
                  unsigned int length)
{
    String message = "";

    for (unsigned int i = 0; i < length; i++)
    {
        message += (char)payload[i];
    }

    String receivedTopic = String(topic);

    Serial.println();
    Serial.println("------------ MQTT ------------");
    Serial.print("Topic   : ");
    Serial.println(receivedTopic);
    Serial.print("Message : ");
    Serial.println(message);

    // ------------------------------------
    // Driver Status
    // ------------------------------------

    if (receivedTopic == TOPIC_STATUS)
    {
        driverStatus = message;

        Serial.print("Driver Status Updated : ");
        Serial.println(driverStatus);
    }

    // ------------------------------------
    // Emergency Topic
    // ------------------------------------

    if (receivedTopic == TOPIC_EMERGENCY)
    {
        emergencyMode = (message == "EMERGENCY");

        if (emergencyMode)
        {
            Serial.println("EMERGENCY MODE ACTIVATED");
        }
        else
        {
            Serial.println("Emergency Cleared");
        }
    }

    Serial.println("------------------------------");
}

//
// ==========================================================
// MQTT RECONNECT
// ==========================================================
//

void reconnectMQTT()
{
    while (!mqttClient.connected())
    {
        Serial.print("Connecting to MQTT...");

        if (mqttClient.connect(CLIENT_ID))
        {
            Serial.println("Connected");

            mqttClient.subscribe(TOPIC_STATUS);
            mqttClient.subscribe(TOPIC_EMERGENCY);

            Serial.println("Subscribed Topics:");

            Serial.println(TOPIC_STATUS);
            Serial.println(TOPIC_EMERGENCY);
        }
        else
        {
            Serial.print("Failed. RC=");
            Serial.print(mqttClient.state());
            Serial.println(" Retry in 2 seconds");

            delay(2000);
        }
    }
}

//
// ==========================================================
// SETUP
// ==========================================================
//

void setup()
{
    Serial.begin(115200);

    pinMode(GREEN_LED, OUTPUT);
    pinMode(YELLOW_LED, OUTPUT);
    pinMode(RED_LED, OUTPUT);

    pinMode(BUZZER, OUTPUT);

    pinMode(TRIG_PIN, OUTPUT);
    pinMode(ECHO_PIN, INPUT);

    digitalWrite(GREEN_LED, LOW);
    digitalWrite(YELLOW_LED, LOW);
    digitalWrite(RED_LED, LOW);

    digitalWrite(BUZZER, LOW);

    dht.begin();

    connectWiFi();

    mqttClient.setServer(
        MQTT_BROKER,
        MQTT_PORT
    );

    mqttClient.setCallback(
        mqttCallback
    );

    reconnectMQTT();

    Serial.println();
    Serial.println("==================================");
    Serial.println("AI DRIVER SAFETY SYSTEM READY");
    Serial.println("==================================");
}
//
// ==========================================================
// ULTRASONIC SENSOR
// ==========================================================
//

float readDistance()
{
    digitalWrite(TRIG_PIN, LOW);
    delayMicroseconds(2);

    digitalWrite(TRIG_PIN, HIGH);
    delayMicroseconds(10);

    digitalWrite(TRIG_PIN, LOW);

    long duration = pulseIn(
        ECHO_PIN,
        HIGH,
        30000
    );

    if (duration == 0)
    {
        return -1;
    }

    float distance = duration * 0.0343 / 2.0;

    return distance;
}

//
// ==========================================================
// READ ALL SENSORS
// ==========================================================
//

void publishSensors()
{
    // Publish every second
    if (millis() - lastSensorPublish < SENSOR_INTERVAL)
    {
        return;
    }

    lastSensorPublish = millis();

    // ----------------------------------------
    // Temperature & Humidity
    // ----------------------------------------

    temperature = dht.readTemperature();

    humidity = dht.readHumidity();

    if (isnan(temperature))
        temperature = 0;

    if (isnan(humidity))
        humidity = 0;

    // ----------------------------------------
    // MQ Gas Sensor
    // ----------------------------------------

    gasValue = analogRead(MQ_PIN);

    // ----------------------------------------
    // Ultrasonic Sensor
    // ----------------------------------------

    distanceCM = readDistance();

    // ----------------------------------------
    // MQTT Publish
    // ----------------------------------------

    mqttClient.publish(
        TOPIC_TEMPERATURE,
        String(temperature, 1).c_str()
    );

    mqttClient.publish(
        TOPIC_HUMIDITY,
        String(humidity, 1).c_str()
    );

    mqttClient.publish(
        TOPIC_GAS,
        String(gasValue).c_str()
    );

    mqttClient.publish(
        TOPIC_DISTANCE,
        String(distanceCM, 1).c_str()
    );

    // ----------------------------------------
    // Serial Monitor
    // ----------------------------------------

    Serial.println();
    Serial.println("========== SENSOR DATA ==========");

    Serial.print("Temperature : ");
    Serial.print(temperature);
    Serial.println(" C");

    Serial.print("Humidity    : ");
    Serial.print(humidity);
    Serial.println(" %");

    Serial.print("Gas Value   : ");
    Serial.println(gasValue);

    Serial.print("Distance    : ");
    Serial.print(distanceCM);
    Serial.println(" cm");

    // ----------------------------------------
    // Air Quality Classification
    // ----------------------------------------

    Serial.print("Air Quality : ");

    if (gasValue < 600)
    {
        Serial.println("Normal");
    }
    else if (gasValue < 1200)
    {
        Serial.println("Poor Air Quality");
    }
    else if (gasValue < 2200)
    {
        Serial.println("Smoke Detected");
    }
    else
    {
        Serial.println("Gas Leak");
    }

    // ----------------------------------------
    // Driver Status
    // ----------------------------------------

    Serial.print("Driver Status : ");
    Serial.println(driverStatus);

    Serial.print("Emergency     : ");

    if (emergencyMode)
        Serial.println("YES");
    else
        Serial.println("NO");

    Serial.println("===============================");
}
//
// ==========================================================
// UPDATE OUTPUTS
// ==========================================================
//

void updateOutputs()
{
    // -----------------------------
    // Turn Everything OFF
    // -----------------------------

    digitalWrite(GREEN_LED, LOW);
    digitalWrite(YELLOW_LED, LOW);
    digitalWrite(RED_LED, LOW);

    // -----------------------------
    // EMERGENCY (Highest Priority)
    // -----------------------------

    if (emergencyMode)
    {
        if (millis() - lastBlink >= 300)
        {
            lastBlink = millis();

            flashState = !flashState;

            digitalWrite(
                RED_LED,
                flashState
            );
        }

        digitalWrite(BUZZER, HIGH);

        return;
    }

    // -----------------------------
    // SAFE
    // -----------------------------

    if (driverStatus == "SAFE")
    {
        digitalWrite(GREEN_LED, HIGH);

        digitalWrite(BUZZER, LOW);
    }

    // -----------------------------
    // WARNING
    // -----------------------------

    else if (driverStatus == "WARNING")
    {
        digitalWrite(YELLOW_LED, HIGH);

        if (millis() - lastBlink >= 500)
        {
            lastBlink = millis();

            flashState = !flashState;

            digitalWrite(
                BUZZER,
                flashState
            );
        }
    }

    // -----------------------------
    // DANGER
    // -----------------------------

    else if (driverStatus == "DANGER")
    {
        digitalWrite(RED_LED, HIGH);

        digitalWrite(BUZZER, HIGH);
    }

    // -----------------------------
    // Unknown Status
    // -----------------------------

    else
    {
        digitalWrite(GREEN_LED, LOW);
        digitalWrite(YELLOW_LED, LOW);
        digitalWrite(RED_LED, LOW);

        digitalWrite(BUZZER, LOW);
    }
}

//
// ==========================================================
// LOOP
// ==========================================================
//

void loop()
{
    // -----------------------------
    // WiFi Check
    // -----------------------------

    if (WiFi.status() != WL_CONNECTED)
    {
        connectWiFi();
    }

    // -----------------------------
    // MQTT Check
    // -----------------------------

    if (!mqttClient.connected())
    {
        reconnectMQTT();
    }

    mqttClient.loop();

    // -----------------------------
    // Publish Sensors
    // -----------------------------

    publishSensors();

    // -----------------------------
    // Update LEDs & Buzzer
    // -----------------------------

    updateOutputs();
}
