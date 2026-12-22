

uint8_t calculate_checksum(const String& text){
  uint8_t running_checksum = 0;
  for (int i = 0; i < text.length(); i++){
    running_checksum ^= static_cast<uint8_t>(text[i]);
  }
  return running_checksum;
}

void setup(){
  Serial.begin(115200);
}

void loop(){

  unsigned long timestamp_ms = millis();
  int raw_adc_value = analogRead(36);
  bool status_flag = 1;

  String payload = "PEND,";
  payload += timestamp_ms;
  payload += ",";
  payload += raw_adc_value;
  payload += ",";
  payload += status_flag;

  uint8_t checksum = calculate_checksum(payload);
  Serial.printf("$%s*%02X\r\n",payload.c_str(),static_cast<unsigned int>(checksum));


  delay(500);
 
}