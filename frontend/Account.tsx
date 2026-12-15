import React, { useState } from "react";
import { View, Text, TextInput, Pressable, StyleSheet } from "react-native";
import { client, login } from "./api";
import type { Session, User } from "./events";
export default function Account({
  user,
  onLogin,
  onLogout,
}: {
  user?: User;
  onLogin: (s: Session) => void;
  onLogout: () => void;
}) {
  const [register, toggle] = useState(false),
    [name, setName] = useState(""),
    [email, setEmail] = useState(""),
    [password, setPassword] = useState(""),
    [message, note] = useState(""),
    [busy, setBusy] = useState(false);
  async function submit() {
    if (busy) return;
    const mail = email.trim().toLowerCase();
    if (!/^\S+@\S+\.\S+$/.test(mail) || !password)
      return note("Enter a valid email and password.");
    if (register && (!name.trim() || password.length < 8))
      return note("Enter your name and a password with at least 8 characters.");
    setBusy(true);
    note("");
    try {
      if (register) {
        const u = await client()<User>("/users/", "POST", {
          name: name.trim(),
          email: mail,
          password,
        });
        if (!u?.id) throw Error("The server did not confirm registration.");
        toggle(false);
        setPassword("");
        note("Student account created. Sign in to reserve a seat.");
      } else onLogin(await login(mail, password));
    } catch (e) {
      note(e instanceof Error ? e.message : "Please try again.");
    } finally {
      setBusy(false);
    }
  }
  const button = (text: string, action: () => void, primary = true) => (
    <Pressable
      accessibilityRole="button"
      disabled={busy}
      onPress={action}
      style={({ pressed }) => [
        s.button,
        {
          backgroundColor: primary ? "#173E56" : "#E1F2F6",
          opacity: pressed || busy ? 0.65 : 1,
        },
      ]}
    >
      <Text style={{ fontWeight: "700", color: primary ? "white" : "#173E56" }}>
        {text}
      </Text>
    </Pressable>
  );
  if (user)
    return (
      <View style={s.stack}>
        <Text style={s.title}>{user.name}</Text>
        <Text style={s.caption}>{user.role}</Text>
        {button("Sign out", onLogout)}
      </View>
    );
  return (
    <View style={s.stack}>
      <Text style={s.title}>
        {register ? "Join EventLink" : "Welcome back"}
      </Text>
      <Text style={s.caption}>
        {register
          ? "Create a student account with your university email."
          : "Sign in to access your campus account."}
      </Text>
      {register && (
        <>
          <Text style={s.label}>Full name</Text>
          <TextInput
            style={s.field}
            accessibilityLabel="Full name"
            value={name}
            onChangeText={setName}
            maxLength={100}
          />
        </>
      )}
      <Text style={s.label}>Email</Text>
      <TextInput
        style={s.field}
        accessibilityLabel="Email"
        autoCapitalize="none"
        keyboardType="email-address"
        value={email}
        autoComplete="email"
        onChangeText={setEmail}
      />
      <Text style={s.label}>Password</Text>
      <TextInput
        style={s.field}
        accessibilityLabel="Password"
        secureTextEntry
        autoCapitalize="none"
        value={password}
        onChangeText={setPassword}
        onSubmitEditing={submit}
      />
      {!!message && (
        <Text accessibilityLiveRegion="polite" style={s.caption}>
          {message}
        </Text>
      )}
      {button(
        busy ? "Please wait…" : register ? "Register student" : "Sign in",
        submit,
      )}
      {button(
        register ? "Back to sign in" : "Create student account",
        () => {
          toggle(!register);
          setPassword("");
          note("");
        },
        false,
      )}
    </View>
  );
}
const s = StyleSheet.create({
  stack: { gap: 13 },
  title: { fontSize: 31, fontWeight: "800", color: "#173E56" },
  label: { fontWeight: "700", color: "#006D74" },
  caption: { fontSize: 16, lineHeight: 23, color: "#365B6E" },
  field: {
    height: 50,
    paddingHorizontal: 15,
    borderRadius: 16,
    borderWidth: 1,
    borderColor: "#CADFE8",
    backgroundColor: "white",
    fontSize: 16,
    color: "#173E56",
  },
  button: {
    minHeight: 46,
    alignItems: "center",
    justifyContent: "center",
    borderRadius: 24,
  },
});
