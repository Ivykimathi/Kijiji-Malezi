const API_ROOT = "/api/v1";
const TOKEN_KEY = "malezi-session";

export function getToken() {
  return window.localStorage.getItem(TOKEN_KEY) || "";
}

export function setToken(token) {
  if (token) window.localStorage.setItem(TOKEN_KEY, token);
  else window.localStorage.removeItem(TOKEN_KEY);
}

async function request(path, options = {}) {
  const headers = { ...options.headers };
  if (options.body) headers["Content-Type"] = "application/json";
  const token = getToken();
  if (token) headers.Authorization = `Bearer ${token}`;

  let response;
  try {
    response = await fetch(`${API_ROOT}${path}`, { ...options, headers });
  } catch {
    throw new Error("Could not reach the village. Check that the Python API is running.");
  }

  if (response.status === 204) return null;
  const body = await response.json().catch(() => ({}));
  if (!response.ok) {
    if (response.status === 401) setToken("");
    const detail = body.detail;
    const message = typeof detail === "string"
      ? detail
      : Array.isArray(detail)
        ? detail.map((item) => item.msg).filter(Boolean).join(" ")
        : "Something went wrong. Please try again.";
    const error = new Error(message || "Something went wrong. Please try again.");
    error.status = response.status;
    throw error;
  }
  return body;
}

function remember(result) {
  setToken(result.token);
  return result;
}

export const api = {
  register: (account) => request("/auth/register", { method: "POST", body: JSON.stringify(account) }).then(remember),
  login: (account) => request("/auth/login", { method: "POST", body: JSON.stringify(account) }).then(remember),
  logout: async () => {
    try {
      await request("/auth/logout", { method: "POST" });
    } catch {
      /* The session is already gone. */
    }
    setToken("");
  },
  me: () => request("/me"),
  updateProfile: (profile) => request("/me", { method: "PATCH", body: JSON.stringify(profile) }),
  home: () => request("/home"),
  notices: () => request("/notices"),
  readNotice: (noticeId) => request(`/notices/${noticeId}/read`, { method: "POST" }),
  journal: () => request("/journal"),
  addJournal: (entry) => request("/journal", { method: "POST", body: JSON.stringify(entry) }),
  deleteJournal: (entryId) => request(`/journal/${entryId}`, { method: "DELETE" }),
  checkout: (interval) => request("/billing/checkout", { method: "POST", body: JSON.stringify({ interval }) }),
  giftPlus: (recipientEmail) => request("/billing/gift", {
    method: "POST",
    body: JSON.stringify({ recipient_email: recipientEmail })
  }),
  featureCircle: (circleId) => request("/billing/feature", {
    method: "POST",
    body: JSON.stringify({ circle_id: circleId })
  }),
  receipts: () => request("/billing/receipts"),
  getCircles: () => request("/circles"),
  createCircle: (circle) => request("/circles", { method: "POST", body: JSON.stringify(circle) }),
  getPosts: (circleId) => request(`/circles/${circleId}/posts`),
  getEvents: (circleId, displayName) =>
    request(`/circles/${circleId}/events${displayName ? `?display_name=${encodeURIComponent(displayName)}` : ""}`),
  joinCircle: (circleId, displayName) => request(`/circles/${circleId}/join`, {
    method: "POST",
    body: JSON.stringify({ display_name: displayName })
  }),
  createPost: (circleId, post) => request(`/circles/${circleId}/posts`, {
    method: "POST",
    body: JSON.stringify(post)
  }),
  createEvent: (circleId, event) => request(`/circles/${circleId}/events`, {
    method: "POST",
    body: JSON.stringify(event)
  }),
  rsvpToEvent: (eventId, displayName) => request(`/events/${eventId}/rsvps`, {
    method: "POST",
    body: JSON.stringify({ display_name: displayName })
  }),
  addComment: (postId, comment) => request(`/posts/${postId}/comments`, {
    method: "POST",
    body: JSON.stringify(comment)
  }),
  reportPost: (postId, report) => request(`/posts/${postId}/reports`, {
    method: "POST",
    body: JSON.stringify(report)
  }),
  reportComment: (commentId, report) => request(`/comments/${commentId}/reports`, {
    method: "POST",
    body: JSON.stringify(report)
  }),
  getModerationReports: () => request("/moderation/reports"),
  resolveModerationReport: (reportId, resolution) => request(`/moderation/reports/${reportId}`, {
    method: "PATCH",
    body: JSON.stringify(resolution)
  }),
  getResources: (category = "", access = "open") => {
    const params = new URLSearchParams();
    if (category) params.set("category", category);
    if (access && access !== "open") params.set("access", access);
    const query = params.toString();
    return request(`/resources${query ? `?${query}` : ""}`);
  },
  createResource: (resource) => request("/resources", { method: "POST", body: JSON.stringify(resource) }),
  saveResource: (resourceId, saved) => request(`/resources/${resourceId}/save?saved=${saved ? "true" : "false"}`, { method: "PUT" }),
  requestResource: (resourceId, requestDetails) => request(`/resources/${resourceId}/requests`, {
    method: "POST",
    body: JSON.stringify(requestDetails)
  }),
  getRequests: (displayName) => request(`/requests?display_name=${encodeURIComponent(displayName)}`),
  updateRequestStatus: (requestId, actorName, status, handoverNote = "", delivery = "meet") => request(`/requests/${requestId}/status`, {
    method: "PATCH",
    body: JSON.stringify({ actor_name: actorName, status, handover_note: handoverNote, delivery })
  }),
  guidanceLibrary: () => request("/guidance/library"),
  childGuidance: () => request("/guidance/child"),
  getCheckins: () => request("/mamawell/checkins"),
  addCheckin: (entry) => request("/mamawell/checkins", { method: "POST", body: JSON.stringify(entry) }),
  getStories: () => request("/mamawell/stories"),
  addStory: (story) => request("/mamawell/stories", { method: "POST", body: JSON.stringify(story) }),
  replyStory: (storyId, body) => request(`/mamawell/stories/${storyId}/replies`, {
    method: "POST",
    body: JSON.stringify({ body })
  }),
  getExpertSessions: () => request("/mamawell/sessions"),
  askExpert: (sessionId, body) => request(`/mamawell/sessions/${sessionId}/questions`, {
    method: "POST",
    body: JSON.stringify({ body })
  }),
  replyExpert: (questionId, body) => request(`/mamawell/questions/${questionId}/replies`, {
    method: "POST",
    body: JSON.stringify({ body })
  }),
  verifyExpert: (sessionId) => request(`/mamawell/sessions/${sessionId}/verify`, { method: "POST" }),
  getClinicians: () => request("/mamawell/clinicians"),
  askClinician: (clinicianId, body) => request(`/mamawell/clinicians/${clinicianId}/questions`, {
    method: "POST",
    body: JSON.stringify({ body })
  }),
  replyClinician: (questionId, body) => request(`/mamawell/clinician-questions/${questionId}/replies`, {
    method: "POST",
    body: JSON.stringify({ body })
  }),
  verifyClinician: (clinicianId) => request(`/mamawell/clinicians/${clinicianId}/verify`, { method: "POST" }),
  featureClinician: (clinicianId) => request(`/mamawell/clinicians/${clinicianId}/feature`, { method: "POST" })
};
