import React, { useEffect, useState } from "react";
import {
  View,
  Text,
  Pressable,
  ScrollView,
  TextInput,
  Image,
  StyleSheet as S,
  ActivityIndicator,
  BackHandler,
} from "react-native";
import { api, clubs, sample, getEvents, CampusEvent } from "./events";
const ink = "#173E56",
  accent = "#006D74",
  muted = "#486475",
  paper = "#F8FCFD";
// Campus photo: https://www.ada.edu.az/assets/img/location-campus/m-campus-01-v2.jpg
const art = require("./assets/ada-campus.jpg");
const day = (e: CampusEvent) =>
  new Date(e.date).toLocaleDateString("en-GB", {
    day: "numeric",
    month: "short",
  });
const time = (e: CampusEvent) =>
  new Date(e.date).toLocaleTimeString("en-GB", {
    hour: "2-digit",
    minute: "2-digit",
  });
const club = (e: CampusEvent) =>
  api
    ? e.club_id == null
      ? "Campus"
      : "Club " + e.club_id
    : clubs[e.club_id || 0];
export default function Campus() {
  const [events, setEvents] = useState<CampusEvent[]>(api ? [] : sample);
  const [status, setStatus] = useState(api ? "loading" : "ready");
  const [retry, reload] = useState(0);
  const [query, search] = useState(""),
    [filter, choose] = useState("All");
  const [mine, plan] = useState(false),
    [active, open] = useState<CampusEvent | null>(null);
  const [tickets, save] = useState<number[]>([]);
  useEffect(() => {
    if (!api) return;
    const c = new AbortController();
    setStatus("loading");
    const timer = setTimeout(() => {
      c.abort();
      setStatus("error");
    }, 12000);
    getEvents(c.signal)
      .then((data) => {
        if (!c.signal.aborted) {
          setEvents(data);
          setStatus("ready");
        }
      })
      .catch(() => {
        if (!c.signal.aborted) setStatus("error");
      })
      .finally(() => clearTimeout(timer));
    return () => {
      clearTimeout(timer);
      c.abort();
    };
  }, [retry]);
  useEffect(() => {
    if (active) {
      const sub = BackHandler.addEventListener("hardwareBackPress", () => {
        open(null);
        return true;
      });
      return () => sub.remove();
    }
  }, [active]);
  function reset() {
    search("");
    choose("All");
  }
  function tab(b: boolean) {
    plan(b);
    open(null);
    reset();
  }
  const list = events.filter((e) =>
    mine
      ? tickets.includes(e.id)
      : (filter === "All" || filter === e.category) &&
        [e.title, e.category, e.location, club(e), day(e)]
          .join(" ")
          .toLowerCase()
          .includes(query.trim().toLowerCase()),
  );
  const first = !mine && list[0]?.id === 1 && !api ? list[0] : null;
  const booked = active && tickets.includes(active.id);
  const left = (e: CampusEvent) =>
    e.capacity -
    ([12, 18, 45, 8, 25][e.id - 1] || 0) -
    Number(tickets.includes(e.id));
  function button(label: string, fn: () => void, selected = true) {
    return (
      <Pressable
        accessibilityRole="button"
        key={label}
        onPress={fn}
        style={({ pressed }) => [
          s.btn,
          {
            backgroundColor: selected ? ink : "#E1F2F6",
            opacity: pressed ? 0.72 : 1,
          },
        ]}
      >
        <Text style={{ fontWeight: "700", color: selected ? "white" : ink }}>
          {label}
        </Text>
      </Pressable>
    );
  }
  return (
    <View style={s.page}>
      <View style={[s.row, { padding: 18 }]}>
        <Text style={s.logo}>
          Event<Text style={{ color: accent }}>Link</Text>
        </Text>
        <Text style={s.small}>{api ? "Live feed" : "Sample data"}</Text>
      </View>
      {active ? (
        <ScrollView key="details" contentContainerStyle={s.pad}>
          <Pressable
            accessibilityRole="button"
            onPress={() => open(null)}
            style={{ paddingVertical: 12 }}
          >
            <Text style={s.bold}>‹ {mine ? "My schedule" : "Discover"}</Text>
          </Pressable>
          {!api && active.id === 1 && <Image source={art} style={s.hero} />}
          <Text style={s.small}>
            {club(active)} / {active.category}
          </Text>
          <Text style={s.title}>{active.title}</Text>
          <Text style={s.bold}>
            {day(active)} at {time(active)} · {active.location}
          </Text>
          <Text style={s.body}>{active.description}</Text>
          {api ? (
            <Text style={s.body}>Booking awaits the RSVP API.</Text>
          ) : (
            <>
              <Text accessibilityLiveRegion="polite" style={s.small}>
                {booked
                  ? "Seat reserved in My schedule"
                  : left(active)
                    ? left(active) + " seats left"
                    : "This event is full"}
              </Text>
              {booked
                ? button(
                    "Cancel RSVP",
                    () => save(tickets.filter((id) => id !== active.id)),
                    false,
                  )
                : left(active) > 0
                  ? button("Reserve a seat", () =>
                      save([...tickets, active.id]),
                    )
                  : null}
              {booked && button("View my schedule", () => tab(true))}
            </>
          )}
        </ScrollView>
      ) : (
        <ScrollView
          key={mine ? "plan" : "feed"}
          keyboardShouldPersistTaps="handled"
          contentContainerStyle={s.pad}
        >
          <Text style={s.title}>{mine ? "My schedule" : "Explore campus"}</Text>
          {!mine && (
            <>
              <TextInput
                accessibilityLabel="Search events"
                value={query}
                onChangeText={search}
                placeholder="Search events, clubs or dates"
                placeholderTextColor={muted}
                style={s.input}
              />
              <ScrollView
                horizontal
                showsHorizontalScrollIndicator={false}
                keyboardShouldPersistTaps="handled"
                contentContainerStyle={{ gap: 7 }}
              >
                {["All", ...new Set(events.map((e) => e.category))].map((f) =>
                  button(f, () => choose(f), filter === f),
                )}
              </ScrollView>
            </>
          )}
          {status === "loading" ? (
            <ActivityIndicator color={ink} />
          ) : status === "error" ? (
            <>
              <Text style={s.body}>
                Couldn’t load events. Check your connection.
              </Text>
              {button("Retry", () => reload(retry + 1))}
            </>
          ) : !list.length ? (
            <>
              <Text style={s.body}>
                {mine
                  ? "Your upcoming reservations will appear here."
                  : events.length
                    ? "No events match your search."
                    : "No upcoming events yet."}
              </Text>
              {mine
                ? button("Browse events", () => tab(false))
                : events.length
                  ? button("Clear filters", reset)
                  : button("Refresh", () => reload(retry + 1))}
            </>
          ) : (
            <>
              {first && (
                <Pressable
                  accessibilityRole="button"
                  onPress={() => open(first)}
                  style={{
                    backgroundColor: "#336178",
                    borderRadius: 22,
                    overflow: "hidden",
                  }}
                >
                  <Image source={art} style={[s.hero, { borderRadius: 0 }]} />
                  <View style={[s.row, { padding: 16 }]}>
                    <View style={{ flex: 1 }}>
                      <Text style={{ color: "#A9F7EB", fontWeight: "700" }}>
                        {day(first)} · {time(first)} / {first.location}
                      </Text>
                      <Text style={[s.logo, { color: "white", marginTop: 5 }]}>
                        {first.title}
                      </Text>
                    </View>
                    <Text style={{ fontSize: 25, color: "white" }}>
                      {tickets.includes(1) ? "✓" : "›"}
                    </Text>
                  </View>
                </Pressable>
              )}
              {list.length > Number(!!first) && (
                <Text style={s.bold}>
                  {mine ? "Reserved" : first ? "Coming up" : "Upcoming events"}
                </Text>
              )}
              {list.slice(first ? 1 : 0).map((e) => (
                <Pressable
                  accessibilityRole="button"
                  key={e.id}
                  onPress={() => open(e)}
                  style={[s.row, s.item]}
                >
                  <View
                    style={[
                      s.date,
                      {
                        backgroundColor: ["#D8F3F7", "#D5ECFA", "#C8F0EC"][
                          e.id % 3
                        ],
                      },
                    ]}
                  >
                    <Text style={s.bold}>{day(e).split(" ")[0]}</Text>
                    <Text style={s.small}>{day(e).split(" ")[1]}</Text>
                  </View>
                  <View style={{ flex: 1, gap: 4 }}>
                    <Text style={s.small}>
                      {club(e)}
                      {!api &&
                        (tickets.includes(e.id)
                          ? "  ·  Reserved"
                          : !left(e)
                            ? "  ·  Full"
                            : "")}
                    </Text>
                    <Text style={s.bold}>{e.title}</Text>
                    <Text style={{ color: muted }}>
                      {time(e)} · {e.location}
                    </Text>
                  </View>
                  <Text style={s.bold}>›</Text>
                </Pressable>
              ))}
            </>
          )}
        </ScrollView>
      )}
      {!api && (
        <View
          style={[
            s.row,
            {
              padding: 12,
              justifyContent: "space-evenly",
              borderTopWidth: 1,
              borderColor: "#CDE5EA",
            },
          ]}
        >
          {button("Discover", () => tab(false), !mine)}
          {button(
            "My schedule (" + tickets.length + ")",
            () => tab(true),
            mine,
          )}
        </View>
      )}
    </View>
  );
}
const s = S.create({
  page: {
    flex: 1,
    width: "100%",
    maxWidth: 650,
    alignSelf: "center",
    backgroundColor: paper,
  },
  row: {
    flexDirection: "row",
    alignItems: "center",
    justifyContent: "space-between",
    gap: 12,
  },
  pad: { paddingHorizontal: 18, paddingBottom: 30, gap: 16 },
  logo: { fontSize: 24, fontWeight: "900", letterSpacing: -1, color: ink },
  title: { fontSize: 32, fontWeight: "800", letterSpacing: -1.2, color: ink },
  small: { fontSize: 13, fontWeight: "700", color: accent },
  btn: {
    minHeight: 44,
    paddingHorizontal: 16,
    borderRadius: 24,
    alignItems: "center",
    justifyContent: "center",
  },
  input: {
    backgroundColor: "white",
    borderRadius: 16,
    borderWidth: 1,
    borderColor: "#CADFE8",
    paddingHorizontal: 16,
    height: 50,
    fontSize: 16,
    color: ink,
  },
  hero: { width: "100%", height: 168, borderRadius: 20 },
  bold: { fontSize: 18, fontWeight: "700", color: ink },
  body: { color: muted, fontSize: 17, lineHeight: 26 },
  date: {
    width: 58,
    height: 66,
    borderRadius: 15,
    justifyContent: "center",
    alignItems: "center",
  },
  item: { paddingBottom: 14, borderBottomWidth: 1, borderColor: "#DCECF2" },
});
