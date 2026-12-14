export type CampusEvent = {
  id: number;
  title: string;
  description: string;
  category: string;
  location: string;
  date: string;
  capacity: number;
  organizer_id: number;
  club_id: number | null;
  created_at: string;
};
export type RSVP = {
  id: number;
  event_id: number;
  user_id: number;
  status: string;
  created_at: string;
};
export const api = process.env.EXPO_PUBLIC_API_URL?.replace(/\/+$/, "");
export const clubs = ["", "Music Club", "SITE", "Film Club", "Design Club"];
export const sample: CampusEvent[] = [
  [
    "Campus Sessions",
    "Music",
    "Amphitheatre",
    1,
    18,
    60,
    "Join the Music Club for an outdoor evening of acoustic sets and student bands. Bring a friend and arrive 15 minutes early.",
  ],
  [
    "AI beyond the classroom",
    "Tech",
    "Room B201",
    2,
    14,
    24,
    "Meet SITE students and explore how they built their first AI projects. Bring your questions for the panel.",
  ],
  [
    "Short film night",
    "Film",
    "Auditorium",
    3,
    17,
    45,
    "Watch three student shorts and join a conversation with the directors.",
  ],
  [
    "Poster design lab",
    "Design",
    "Studio A",
    5,
    13,
    16,
    "Design a concert poster with the Design Club. Bring a laptop or sketchbook.",
  ],
  [
    "Open mic evening",
    "Music",
    "Student Centre",
    8,
    18,
    35,
    "Play an original song or join the audience. Sign up to perform at the door.",
  ],
].map(([title, category, location, days, hour, capacity, description], i) => {
  const date = new Date();
  date.setDate(date.getDate() + Number(days));
  date.setHours(Number(hour), 0, 0, 0);
  return {
    id: i + 1,
    title: String(title),
    category: String(category),
    location: String(location),
    description: String(description),
    date: date.toISOString(),
    capacity: Number(capacity),
    organizer_id: i + 1,
    club_id: (i % 4) + 1,
    created_at: new Date().toISOString(),
  };
});
export async function getEvents(signal: AbortSignal): Promise<CampusEvent[]> {
  const response = await fetch(api + "/events/", { signal });
  if (!response.ok) throw Error();
  const data = await response.json();
  if (
    !Array.isArray(data) ||
    data.some(
      (e) =>
        !e ||
        typeof e.id !== "number" ||
        !Number.isFinite(Date.parse(e.date)) ||
        ["title", "description", "category", "location"].some(
          (k) => typeof e[k] !== "string",
        ),
    )
  )
    throw Error();
  return data
    .filter((e) => Date.parse(e.date) > Date.now())
    .sort((a, b) => Date.parse(a.date) - Date.parse(b.date));
}
