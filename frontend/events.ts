export type CampusEvent = {
  id: number;
  title: string;
  description: string;
  category: string;
  location: string;
  date: string;
  capacity: number;
  organizer_id: number;
  confirmed_count?: number;
  status?: "approved" | "pending" | "rejected";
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
export type User = {
  id: number;
  name: string;
  role: "student" | "organizer" | "admin";
};
export type Club = {
  id: number;
  name: string;
  owner_id: number;
  status?: string;
  followed?: boolean;
  description?: string;
};
export type Session = { access_token: string; user: User };

export type OrganizerApplication = {
  id: number;
  name: string;
  email: string;
  role: string;
  organizer_application_status: "pending" | "approved" | "rejected" | null;
};
