const API_ROOT = "/api/v1";

async function request(path, options = {}) {
  let response;
  try {
    response = await fetch(`${API_ROOT}${path}`, {
      ...options,
      headers: {
        "Content-Type": "application/json",
        ...options.headers
      }
    });
  } catch {
    throw new Error("Could not reach the server. Check that the Python API is running.");
  }

  const body = await response.json().catch(() => ({}));
  if (!response.ok) {
    throw new Error(body.detail || "Something went wrong. Please try again.");
  }
  return body;
}

export const api = {
  getCircles: () => request("/circles"),
  createCircle: (circle) =>
    request("/circles", {
      method: "POST",
      body: JSON.stringify(circle)
    }),
  getPosts: (circleId) => request(`/circles/${circleId}/posts`),
  getEvents: (circleId, displayName) =>
    request(`/circles/${circleId}/events${displayName ? `?display_name=${encodeURIComponent(displayName)}` : ""}`),
  joinCircle: (circleId, displayName) =>
    request(`/circles/${circleId}/join`, {
      method: "POST",
      body: JSON.stringify({ display_name: displayName })
    }),
  createPost: (circleId, post) =>
    request(`/circles/${circleId}/posts`, {
      method: "POST",
      body: JSON.stringify(post)
    }),
  createEvent: (circleId, event) =>
    request(`/circles/${circleId}/events`, {
      method: "POST",
      body: JSON.stringify(event)
    }),
  rsvpToEvent: (eventId, displayName) =>
    request(`/events/${eventId}/rsvps`, {
      method: "POST",
      body: JSON.stringify({ display_name: displayName })
    }),
  addComment: (postId, comment) =>
    request(`/posts/${postId}/comments`, {
      method: "POST",
      body: JSON.stringify(comment)
    }),
  reportPost: (postId, report) =>
    request(`/posts/${postId}/reports`, {
      method: "POST",
      body: JSON.stringify(report)
    }),
  reportComment: (commentId, report) =>
    request(`/comments/${commentId}/reports`, {
      method: "POST",
      body: JSON.stringify(report)
    }),
  getModerationReports: () => request("/moderation/reports"),
  resolveModerationReport: (reportId, resolution) =>
    request(`/moderation/reports/${reportId}`, {
      method: "PATCH",
      body: JSON.stringify(resolution)
    }),
  getResources: (category = "") =>
    request(`/resources${category ? `?category=${encodeURIComponent(category)}` : ""}`),
  createResource: (resource) =>
    request("/resources", {
      method: "POST",
      body: JSON.stringify(resource)
    }),
  requestResource: (resourceId, requestDetails) =>
    request(`/resources/${resourceId}/requests`, {
      method: "POST",
      body: JSON.stringify(requestDetails)
    }),
  getRequests: (displayName) =>
    request(`/requests?display_name=${encodeURIComponent(displayName)}`),
  updateRequestStatus: (requestId, actorName, status) =>
    request(`/requests/${requestId}/status`, {
      method: "PATCH",
      body: JSON.stringify({ actor_name: actorName, status })
    })
};
