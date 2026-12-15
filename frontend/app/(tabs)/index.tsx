import Live from "../../Live";
import { Platform, View } from "react-native";
import React from "react";
import { SafeAreaView } from "react-native-safe-area-context";
export default function Home() {
  const web = Platform.OS === "web";
  return (
    <SafeAreaView
      style={{ flex: 1, backgroundColor: web ? "#DDEEF3" : "#F8FCFD" }}
    >
      <View
        style={{
          flex: 1,
          width: "100%",
          maxWidth: web ? 440 : 650,
          alignSelf: "center",
          backgroundColor: "#F8FCFD",
        }}
      >
        <Live />
      </View>
    </SafeAreaView>
  );
}
