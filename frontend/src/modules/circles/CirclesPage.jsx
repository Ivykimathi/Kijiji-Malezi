import { useCallback, useEffect, useRef, useState } from "react";
import { api } from "../../api.js";
import "./circles.css";

function formatDate(value) {
  return new Intl.DateTimeFormat("en", { month: "short", day: "numeric" }).format(new Date(value));
}

function formatEventDate(value) {
  return new Intl.DateTimeFormat(undefined, {
    weekday: "short",
    month: "long",
    day: "numeric",
    hour: "numeric",
    minute: "2-digit"
  }).format(new Date(value));
}

function getDateTimeMinimum() {
  const minimum = new Date(Date.now() + 60 * 60 * 1000);
  return new Date(minimum.getTime() - minimum.getTimezoneOffset() * 60000).toISOString().slice(0, 16);
}

const postTypes = [
  { value: "story", label: "Share a story" },
  { value: "question", label: "Ask a question" },
  { value: "advice", label: "Share advice" }
];

const reportReasons = [
  { value: "spam", label: "Spam or misleading content" },
  { value: "harassment", label: "Harassment or harmful language" },
  { value: "unsafe_advice", label: "Unsafe health advice" },
  { value: "other", label: "Something else" }
];

const emptyEvent = { title: "", description: "", starts_at: "", event_format: "Online", location: "" };
const emptyCircle = {
  name: "",
  stage: "All stages",
  description: "",
  welcome_message: "Mothers, fathers, and caregivers are welcome here.",
  visibility: "public"
};

export default function CirclesPage({
  displayName,
  activeTab,
  onActiveTabChange,
  plan = "free",
  onUpgrade = () => {},
  focusCircleId = "",
  onFocusApplied = () => {}
}) {
  const [circles, setCircles] = useState([]);
  const [selectedCircle, setSelectedCircle] = useState(null);
  const [posts, setPosts] = useState([]);
  const [events, setEvents] = useState([]);
  const [moderationReports, setModerationReports] = useState([]);
  const [circleDraft, setCircleDraft] = useState(emptyCircle);
  const [reportTarget, setReportTarget] = useState(null);
  const [reportReason, setReportReason] = useState("spam");
  const [reportDetails, setReportDetails] = useState("");
  const [composerOpen, setComposerOpen] = useState(false);
  const [circleFormOpen, setCircleFormOpen] = useState(false);
  const [postType, setPostType] = useState("story");
  const [eventDraft, setEventDraft] = useState(emptyEvent);
  const [eventFormOpen, setEventFormOpen] = useState(false);
  const [joinedIds, setJoinedIds] = useState(
    () => window.localStorage.getItem("malezi-joined-circles")?.split(",").filter(Boolean) || []
  );
  const [postText, setPostText] = useState("");
  const [postTitle, setPostTitle] = useState("");
  const [commentDrafts, setCommentDrafts] = useState({});
  const [loading, setLoading] = useState(true);
  const [submitting, setSubmitting] = useState(false);
  const [eventSubmitting, setEventSubmitting] = useState(false);
  const [eventsLoading, setEventsLoading] = useState(false);
  const [moderationLoading, setModerationLoading] = useState(false);
  const [circleSubmitting, setCircleSubmitting] = useState(false);
  const [reportSubmitting, setReportSubmitting] = useState(false);
  const [moderationBusyId, setModerationBusyId] = useState(null);
  const [error, setError] = useState("");
  const [success, setSuccess] = useState("");
  const [circleQuery, setCircleQuery] = useState("");
  const [circleStage, setCircleStage] = useState("All");
  const [eventQuery, setEventQuery] = useState("");
  const [eventFrom, setEventFrom] = useState("");
  const [eventTo, setEventTo] = useState("");
  const [eventFormat, setEventFormat] = useState("Any");

  const focusRef = useRef(focusCircleId);
  focusRef.current = focusCircleId;

  const loadCircles = useCallback(async () => {
    try {
      setError("");
      const data = await api.getCircles();
      setCircles(data);
      setJoinedIds(data.filter((circle) => circle.joined).map((circle) => circle.id));
      setSelectedCircle((current) => {
        const focus = focusRef.current;
        if (focus) {
          const match = data.find((circle) => circle.id === focus);
          if (match) return match;
        }
        return data.find((circle) => circle.id === current?.id) || data[0] || null;
      });
    } catch (loadError) {
      setError(loadError.message);
    } finally {
      setLoading(false);
    }
  }, []);

  const loadPosts = useCallback(async (circleId) => {
    if (!circleId) return;
    try {
      const data = await api.getPosts(circleId);
      setPosts(data);
    } catch (loadError) {
      setError(loadError.message);
    }
  }, []);

  const loadEvents = useCallback(async (circleId) => {
    if (!circleId) return;
    setEventsLoading(true);
    try {
      setEvents(await api.getEvents(circleId, displayName));
      return true;
    } catch (loadError) {
      setError(loadError.message);
      return false;
    } finally {
      setEventsLoading(false);
    }
  }, [displayName]);

  const loadModerationReports = useCallback(async () => {
    setModerationLoading(true);
    try {
      setModerationReports(await api.getModerationReports());
      return true;
    } catch (loadError) {
      setError(loadError.message);
      return false;
    } finally {
      setModerationLoading(false);
    }
  }, []);

  useEffect(() => { loadCircles(); }, [loadCircles]);
  useEffect(() => {
    if (!focusCircleId || circles.length === 0) return;
    const match = circles.find((circle) => circle.id === focusCircleId);
    if (!match) return;
    setSelectedCircle(match);
    onFocusApplied();
  }, [focusCircleId, circles, onFocusApplied]);
  useEffect(() => { loadPosts(selectedCircle?.id); }, [selectedCircle?.id, loadPosts]);
  useEffect(() => { loadEvents(selectedCircle?.id); }, [selectedCircle?.id, loadEvents]);
  useEffect(() => {
    if (activeTab === "moderation") loadModerationReports();
  }, [activeTab, loadModerationReports]);

  async function submitCircle(event) {
    event.preventDefault();
    if (!displayName) {
      setError("Set your display name before creating a community.");
      return;
    }
    setCircleSubmitting(true);
    setError("");
    try {
      const created = await api.createCircle({
        ...circleDraft,
        creator_name: displayName,
        name: circleDraft.name.trim(),
        description: circleDraft.description.trim(),
        welcome_message: circleDraft.welcome_message.trim()
      });
      setCircleDraft(emptyCircle);
      setCircleFormOpen(false);
      setSelectedCircle(created);
      setJoinedIds((current) => {
        const next = current.includes(created.id) ? current : [...current, created.id];
        window.localStorage.setItem("malezi-joined-circles", next.join(","));
        return next;
      });
      onActiveTabChange("posts");
      await loadCircles();
      setSelectedCircle(created);
      setSuccess("Your community is ready. You are its first member.");
    } catch (createError) {
      setError(createError.message);
    } finally {
      setCircleSubmitting(false);
    }
  }

  async function joinCircle() {
    if (!displayName) {
      setError("Add your display name in the top bar before joining a circle.");
      return;
    }
    try {
      setError("");
      const membership = await api.joinCircle(selectedCircle.id, displayName);
      setJoinedIds((current) => {
        const next = current.includes(membership.circle_id) ? current : [...current, membership.circle_id];
        window.localStorage.setItem("malezi-joined-circles", next.join(","));
        return next;
      });
      await loadCircles();
      setSuccess(`You joined ${selectedCircle.name}. Welcome in.`);
    } catch (joinError) {
      setError(joinError.message);
    }
  }

  async function submitPost(event) {
    event.preventDefault();
    if (!displayName) {
      setError("Add your display name in the top bar before sharing.");
      return;
    }
    setSubmitting(true);
    setError("");
    try {
      await api.createPost(selectedCircle.id, {
        author_name: displayName,
        post_type: postType,
        title: postTitle.trim(),
        body: postText.trim()
      });
      setPostTitle("");
      setPostText("");
      setPostType("story");
      setComposerOpen(false);
      await loadPosts(selectedCircle.id);
      await loadCircles();
      setSuccess("Your post is now part of the circle.");
    } catch (submitError) {
      setError(submitError.message);
    } finally {
      setSubmitting(false);
    }
  }

  async function submitComment(event, postId) {
    event.preventDefault();
    if (!displayName) {
      setError("Add your display name in the top bar before replying.");
      return;
    }
    const body = (commentDrafts[postId] || "").trim();
    if (!body) return;
    try {
      await api.addComment(postId, { author_name: displayName, body });
      setCommentDrafts((current) => ({ ...current, [postId]: "" }));
      await loadPosts(selectedCircle.id);
    } catch (commentError) {
      setError(commentError.message);
    }
  }

  function closeReportDialog() {
    setReportTarget(null);
    setError("");
  }

  async function submitReport(event) {
    event.preventDefault();
    if (!displayName) {
      setError("Set your display name before reporting content.");
      return;
    }
    setReportSubmitting(true);
    setError("");
    try {
      const report = {
        reporter_name: displayName,
        reason: reportReason,
        details: reportDetails.trim()
      };
      if (reportTarget.type === "post") await api.reportPost(reportTarget.id, report);
      else await api.reportComment(reportTarget.id, report);
      setReportTarget(null);
      setReportDetails("");
      setSuccess("Thank you. The report has been added to the moderation queue.");
    } catch (reportError) {
      setError(reportError.message);
    } finally {
      setReportSubmitting(false);
    }
  }

  async function resolveReport(reportId, action) {
    if (!displayName) {
      setError("Set your display name before reviewing reports.");
      return;
    }
    setModerationBusyId(reportId);
    setError("");
    try {
      await api.resolveModerationReport(reportId, { moderator_name: displayName, action });
      if (await loadModerationReports()) {
        setSuccess(action === "hide" ? "The reported content has been hidden." : "The report has been dismissed.");
      }
    } catch (resolveError) {
      setError(resolveError.message);
    } finally {
      setModerationBusyId(null);
    }
  }

  async function submitEvent(event) {
    event.preventDefault();
    if (!displayName) {
      setError("Add your display name in the top bar before scheduling an event.");
      return;
    }
    setEventSubmitting(true);
    setError("");
    try {
      await api.createEvent(selectedCircle.id, {
        ...eventDraft,
        host_name: displayName,
        title: eventDraft.title.trim(),
        description: eventDraft.description.trim(),
        starts_at: new Date(eventDraft.starts_at).toISOString(),
        location: eventDraft.location.trim()
      });
      setEventDraft(emptyEvent);
      setEventFormOpen(false);
      if (await loadEvents(selectedCircle.id)) setSuccess("Your circle event has been scheduled.");
    } catch (submitError) {
      setError(submitError.message);
    } finally {
      setEventSubmitting(false);
    }
  }

  async function rsvpToEvent(eventId) {
    if (!displayName) {
      setError("Add your display name in the top bar before responding to an event.");
      return;
    }
    try {
      setError("");
      await api.rsvpToEvent(eventId, displayName);
      if (await loadEvents(selectedCircle.id)) setSuccess("You are on the attendee list.");
    } catch (rsvpError) {
      setError(rsvpError.message);
    }
  }

  useEffect(() => {
    if (!success) return undefined;
    const timer = window.setTimeout(() => setSuccess(""), 3500);
    return () => window.clearTimeout(timer);
  }, [success]);

  const visibleCircles = circles.filter((circle) => {
    const query = circleQuery.trim().toLowerCase();
    const matchesQuery = !query || circle.name.toLowerCase().includes(query);
    const matchesStage = circleStage === "All" || circle.stage === circleStage;
    return matchesQuery && matchesStage;
  });

  function eventDay(value) {
    const date = new Date(value);
    const month = String(date.getMonth() + 1).padStart(2, "0");
    const day = String(date.getDate()).padStart(2, "0");
    return `${date.getFullYear()}-${month}-${day}`;
  }

  const visibleEvents = events.filter((circleEvent) => {
    const query = eventQuery.trim().toLowerCase();
    const haystack = `${circleEvent.title} ${circleEvent.host_name} ${circleEvent.location}`.toLowerCase();
    const day = eventDay(circleEvent.starts_at);
    const matchesQuery = !query || haystack.includes(query);
    const matchesFrom = !eventFrom || day >= eventFrom;
    const matchesTo = !eventTo || day <= eventTo;
    const matchesFormat = eventFormat === "Any" || circleEvent.event_format === eventFormat;
    return matchesQuery && matchesFrom && matchesTo && matchesFormat;
  });

  return (
    <section className="circles-page">
      <header className="page-intro">
        <div>
          <p className="kicker">Circles</p>
          <h1>
            {activeTab === "communities" ? "Find your people." : activeTab === "events" ? "Sit together." : activeTab === "moderation" ? "Keep it kind." : "The conversation."}
          </h1>
          <p>
            {activeTab === "communities"
              ? "Choose a circle for the season you are in, or open a small one of your own."
              : activeTab === "events"
                ? "A short check-in is enough. Online, or somewhere public."
                : activeTab === "moderation"
                  ? "Hide what does not belong here. Leave the rest alone."
                  : "Questions, stories, and advice."}
          </p>
        </div>
        <div className="intro-actions">
          <div className="intro-stat">
            <strong>{String(circles.length).padStart(2, "0")}</strong>
            <span>communities</span>
          </div>
          {activeTab === "communities" && (
            <button className="button button-dark" type="button" onClick={() => setCircleFormOpen((open) => !open)}>
              {circleFormOpen ? "Close form" : "Create a community"} <span aria-hidden="true">{circleFormOpen ? "−" : "+"}</span>
            </button>
          )}
        </div>
      </header>



      {error && !reportTarget && (
        <div className="inline-alert" role="alert">
          <span>{error}</span>
          {error.includes("Mama Plus") && <button type="button" onClick={onUpgrade}>See Mama Plus</button>}
          <button onClick={() => setError("")} aria-label="Dismiss error">×</button>
        </div>
      )}
      {success && <div className="inline-success" role="status">{success}</div>}

      {circleFormOpen && (
        <form className="community-create-panel" onSubmit={submitCircle}>
          <div className="community-form-heading">
            <div>
              <p className="eyebrow">START A COMMUNITY</p>
              <h2>Create a circle</h2>
            </div>
            <span>Created by {displayName || "you"}</span>
          </div>
          <label>
            Community name
            <input
              value={circleDraft.name}
              onChange={(event) => setCircleDraft({ ...circleDraft, name: event.target.value })}
              placeholder="e.g. Fathers and partners"
              maxLength={60}
              minLength={3}
              required
            />
          </label>
          <label>
            Who is this circle for?
            <select value={circleDraft.stage} onChange={(event) => setCircleDraft({ ...circleDraft, stage: event.target.value })}>
              <option>All stages</option>
              <option>Pregnancy</option>
              <option>Postpartum</option>
              <option>First-time parents</option>
              <option>Fathers &amp; partners</option>
            </select>
          </label>
          <label>
            Description
            <textarea
              value={circleDraft.description}
              onChange={(event) => setCircleDraft({ ...circleDraft, description: event.target.value })}
              placeholder="What kind of support or conversation belongs here?"
              maxLength={300}
              minLength={5}
              rows="2"
              required
            />
          </label>
          <label>
            Welcome message
            <input
              value={circleDraft.welcome_message}
              onChange={(event) => setCircleDraft({ ...circleDraft, welcome_message: event.target.value })}
              maxLength={200}
              required
            />
          </label>
          <label className="quiet-check">
            <input
              type="checkbox"
              checked={circleDraft.visibility === "private"}
              onChange={(event) => {
                if (event.target.checked && plan !== "plus") {
                  onUpgrade();
                  return;
                }
                setCircleDraft({ ...circleDraft, visibility: event.target.checked ? "private" : "public" });
              }}
            />
            <span>Keep this circle private. Only Mama Plus, and only the mamas you tell.</span>
          </label>
          <div className="community-form-footer">
            <span>Creating a circle also adds you as its first member.</span>
            <button className="button button-dark" type="submit" disabled={circleSubmitting}>
              {circleSubmitting ? "Creating…" : "Create community"} <span aria-hidden="true">→</span>
            </button>
          </div>
        </form>
      )}

      {activeTab === "communities" && (
        <>
          <div className="section-heading circle-section-heading" id="circle-list">
            <div>
              <p className="kicker">Open circles</p>
              <h2>Select a community</h2>
            </div>
          </div>
          <div className="finder">
            <input
              type="search"
              value={circleQuery}
              onChange={(event) => setCircleQuery(event.target.value)}
              placeholder="Search circles by name"
              aria-label="Search circles by name"
            />
            <select value={circleStage} onChange={(event) => setCircleStage(event.target.value)} aria-label="Filter circles by stage">
              {["All", "Pregnancy", "Postpartum", "First-time parents", "All stages", "Fathers & partners"].map((stage) => (
                <option key={stage} value={stage}>{stage === "All" ? "Any stage" : stage}</option>
              ))}
            </select>
          </div>

          {loading ? (
            <div className="loading-state">Getting the circles ready…</div>
          ) : circles.length === 0 ? (
            <div className="empty-feed">There are no communities yet. Start one to bring people together.</div>
          ) : visibleCircles.length === 0 ? (
            <div className="empty-feed">No circles match that search.</div>
          ) : (
            <div className="circle-grid">
              {visibleCircles.map((circle, index) => {
                const isSelected = selectedCircle?.id === circle.id;
                return (
                  <button
                    key={circle.id}
                    className={`circle-card circle-card-${index + 1} ${isSelected ? "circle-selected" : ""}`}
                    onClick={() => {
                      setSelectedCircle(circle);
                      onActiveTabChange("posts");
                    }}
                    aria-pressed={isSelected}
                  >
                    <span className="circle-card-top">
                      <span className="circle-monogram" aria-hidden="true">{circle.short_name}</span>
                      <span className="circle-badges">
                        <span className="circle-stage">{circle.stage}</span>
                        {circle.visibility === "private" && <span className="circle-stage is-private">Private</span>}
                        {circle.is_featured ? <span className="circle-stage is-hosted">Hosted</span> : null}
                      </span>
                    </span>
                    <strong className="circle-name">{circle.name}</strong>
                    <span className="circle-description">{circle.description}</span>
                    <span className="circle-card-foot">
                      <span className="circle-card-stats">
                        <span>{circle.member_count} {circle.member_count === 1 ? "member" : "members"}</span>
                        <span className="circle-card-stat-divider" aria-hidden="true">·</span>
                        <span>{circle.post_count} {circle.post_count === 1 ? "conversation" : "conversations"}</span>
                      </span>
                      <span className={`circle-card-action ${isSelected ? "is-selected" : ""}`}>
                        {isSelected ? "Selected" : "View circle"} <span aria-hidden="true">{isSelected ? "✓" : "→"}</span>
                      </span>
                    </span>
                  </button>
                );
              })}
            </div>
          )}
        </>
      )}

      {selectedCircle && activeTab !== "communities" && activeTab !== "moderation" && (
        <section className="circle-room">
          <div className="room-heading">
            <div className="room-identity">
              <span className="room-monogram" aria-hidden="true">{selectedCircle.short_name}</span>
              <div className="room-heading-copy">
                <span className="room-stage">{selectedCircle.stage}</span>
                <h2>{selectedCircle.name}</h2>
              </div>
            </div>
            <div className="room-actions">
              {joinedIds.includes(selectedCircle.id) ? (
                <span className="joined-badge"><span aria-hidden="true">✓</span> You are in this circle</span>
              ) : (
                <button className="button button-outline" onClick={joinCircle}>Join this circle <span aria-hidden="true">→</span></button>
              )}
            </div>
          </div>

          {activeTab === "posts" ? (
            <div className="discussion-layout">
              <div className="posts-panel">
                <div className="feed-header">
                  <h3>Recent conversations</h3>
                  <button className="button button-dark" type="button" onClick={() => setComposerOpen((open) => !open)}>
                    {composerOpen ? "Close editor" : "Create a post"} <span aria-hidden="true">{composerOpen ? "−" : "+"}</span>
                  </button>
                </div>
                {composerOpen && <form className="post-composer" onSubmit={submitPost}>
                  <div className="composer-avatar" aria-hidden="true">{displayName ? displayName.slice(0, 1).toUpperCase() : "Y"}</div>
                  <div className="composer-fields">
                    <span className="composer-prompt">What would you like to share?</span>
                    <div className="post-type-options" role="group" aria-label="Choose a post type">
                      {postTypes.map((type) => (
                        <button key={type.value} type="button" className={postType === type.value ? "selected" : ""} aria-pressed={postType === type.value} onClick={() => setPostType(type.value)}>
                          {type.label}
                        </button>
                      ))}
                    </div>
                    <label className="sr-only" htmlFor="post-title">Post title</label>
                    <input
                      id="post-title"
                      placeholder={postType === "question" ? "What would you like to ask?" : postType === "advice" ? "Give your advice a title" : "Give your story a title"}
                      value={postTitle}
                      onChange={(event) => setPostTitle(event.target.value)}
                      maxLength={100}
                      required
                    />
                    <label className="sr-only" htmlFor="post-body">Your message</label>
                    <textarea
                      id="post-body"
                      placeholder={postType === "question" ? "Ask your circle for ideas or support…" : postType === "advice" ? "Share something that may help another mother…" : "Share a small win or something you have learned…"}
                      value={postText}
                      onChange={(event) => setPostText(event.target.value)}
                      maxLength={1200}
                      rows="3"
                      required
                    />
                    <div className="composer-footer">
                      <span>Kindness first. Your story is yours to share.</span>
                      <button className="button button-dark" type="submit" disabled={submitting}>
                        {submitting ? "Sharing…" : "Share with the circle"} <span aria-hidden="true">→</span>
                      </button>
                    </div>
                  </div>
                </form>}
                <div className="post-feed">
                  {posts.length === 0 ? (
                    <div className="empty-feed">It is quiet in here for now. Start a conversation when you are ready.</div>
                  ) : posts.map((post) => (
                    <article className="post-card" key={post.id}>
                      <div className="post-topline">
                        <span className="post-avatar" aria-hidden="true">{post.author_name.slice(0, 1).toUpperCase()}</span>
                        <div className="post-author"><strong>{post.author_name}</strong><span>{formatDate(post.created_at)} <i>·</i> {selectedCircle.name}</span></div>
                        <span className={`post-kind post-kind-${post.post_type || "story"}`}>
                          {postTypes.find((type) => type.value === post.post_type)?.label || "Share a story"}
                        </span>
                        <button
                          className="report-button"
                          type="button"
                          onClick={() => {
                            setError("");
                            setReportTarget({ type: "post", id: post.id, title: post.title });
                          }}
                        >
                          Report post
                        </button>
                      </div>
                      <h3>{post.title}</h3>
                      <p className="post-body">{post.body}</p>
                      <div className="comment-list">
                        {post.comments.map((comment) => (
                          <div className="comment" key={comment.id}>
                            <span className="comment-avatar" aria-hidden="true">{comment.author_name.slice(0, 1).toUpperCase()}</span>
                            <p><strong>{comment.author_name}</strong><span>{comment.body}</span></p>
                            <button
                              className="comment-report"
                              type="button"
                              aria-label={`Report comment by ${comment.author_name}`}
                              onClick={() => {
                                setError("");
                                setReportTarget({ type: "comment", id: comment.id, title: `Comment by ${comment.author_name}` });
                              }}
                            >
                              Report
                            </button>
                          </div>
                        ))}
                      </div>
                      <form className="comment-form" onSubmit={(event) => submitComment(event, post.id)}>
                        <label className="sr-only" htmlFor={`comment-${post.id}`}>Write a supportive reply</label>
                        <input
                          id={`comment-${post.id}`}
                          placeholder="Leave a kind reply…"
                          value={commentDrafts[post.id] || ""}
                          onChange={(event) => setCommentDrafts((current) => ({ ...current, [post.id]: event.target.value }))}
                          maxLength={500}
                        />
                        <button type="submit" disabled={!commentDrafts[post.id]?.trim()}>Reply <span aria-hidden="true">→</span></button>
                      </form>
                    </article>
                  ))}
                </div>
              </div>
            </div>
          ) : (
            <section className="events-panel" aria-label={`${selectedCircle.name} events`}>
              <div className="events-heading">
                <h3>Upcoming meetups</h3>
                <button className="button button-dark" onClick={() => setEventFormOpen((open) => !open)}>
                  {eventFormOpen ? "Close form" : "Schedule an event"} <span aria-hidden="true">+</span>
                </button>
              </div>

              {eventFormOpen && (
                <form className="event-form" onSubmit={submitEvent}>
                  <div className="event-form-title">
                    <div><p className="eyebrow">PLAN SOMETHING TOGETHER</p><h4>New circle event</h4></div>
                    <span>Hosted by {displayName || "you"}</span>
                  </div>
                  <label>
                    Event name
                    <input
                      value={eventDraft.title}
                      onChange={(event) => setEventDraft({ ...eventDraft, title: event.target.value })}
                      placeholder="e.g. New mothers coffee morning"
                      maxLength={100}
                      required
                    />
                  </label>
                  <div className="event-form-row">
                    <label>
                      Date and time
                      <input type="datetime-local" value={eventDraft.starts_at} min={getDateTimeMinimum()} onChange={(event) => setEventDraft({ ...eventDraft, starts_at: event.target.value })} required />
                    </label>
                    <label>
                      Format
                      <select value={eventDraft.event_format} onChange={(event) => setEventDraft({ ...eventDraft, event_format: event.target.value })}>
                        <option>Online</option>
                        <option>In person</option>
                      </select>
                    </label>
                  </div>
                  <label>
                    {eventDraft.event_format === "Online" ? "Meeting details" : "Meeting place"}
                    <input
                      value={eventDraft.location}
                      onChange={(event) => setEventDraft({ ...eventDraft, location: event.target.value })}
                      placeholder={eventDraft.event_format === "Online" ? "e.g. Online community room" : "e.g. A public place in your area"}
                      maxLength={120}
                      required
                    />
                  </label>
                  <label>
                    Details <span className="optional">(optional)</span>
                    <textarea value={eventDraft.description} onChange={(event) => setEventDraft({ ...eventDraft, description: event.target.value })} placeholder="What can people expect?" maxLength={800} rows="3" />
                  </label>
                  <div className="event-form-footer">
                    <span>Share only public meetup details. Keep personal contact information private.</span>
                    <button className="button button-dark" type="submit" disabled={eventSubmitting}>
                      {eventSubmitting ? "Scheduling…" : "Schedule event"} <span aria-hidden="true">→</span>
                    </button>
                  </div>
                </form>
              )}

              <div className="finder">
                <input
                  type="search"
                  value={eventQuery}
                  onChange={(event) => setEventQuery(event.target.value)}
                  placeholder="Search by name, host, or place"
                  aria-label="Search meetups"
                />
                <label>
                  From
                  <input type="date" value={eventFrom} onChange={(event) => setEventFrom(event.target.value)} />
                </label>
                <label>
                  To
                  <input type="date" value={eventTo} onChange={(event) => setEventTo(event.target.value)} />
                </label>
                <select value={eventFormat} onChange={(event) => setEventFormat(event.target.value)} aria-label="Filter meetups by format">
                  <option value="Any">Any format</option>
                  <option>Online</option>
                  <option>In person</option>
                </select>
              </div>

              {eventsLoading ? (
                <div className="loading-state">Checking upcoming events…</div>
              ) : events.length === 0 ? (
                <div className="empty-events">
                  <h4>No upcoming events yet</h4>
                  <p>Start with a simple online check-in or a public meetup in your area.</p>
                  <button className="text-button" onClick={() => setEventFormOpen(true)}>Schedule the first event <span aria-hidden="true">→</span></button>
                </div>
              ) : visibleEvents.length === 0 ? (
                <div className="empty-events">
                  <h4>No meetups match</h4>
                  <p>Try another name, date, or format.</p>
                </div>
              ) : (
                <div className="events-list">
                  {visibleEvents.map((circleEvent) => (
                    <article className="event-card" key={circleEvent.id}>
                      <div className="event-date-rail">
                        <span>{new Intl.DateTimeFormat(undefined, { month: "short" }).format(new Date(circleEvent.starts_at))}</span>
                        <strong>{new Intl.DateTimeFormat(undefined, { day: "2-digit" }).format(new Date(circleEvent.starts_at))}</strong>
                      </div>
                      <div className="event-card-content">
                        <div className="event-card-heading">
                          <div>
                            <span className="event-format">{circleEvent.event_format}</span>
                            <h4>{circleEvent.title}</h4>
                          </div>
                          <span className="event-rsvp-count">{circleEvent.rsvp_count} attending</span>
                        </div>
                        <p className="event-description">{circleEvent.description || "A chance for circle members to connect."}</p>
                        <div className="event-details">
                          <span>{formatEventDate(circleEvent.starts_at)}</span>
                          <span>{circleEvent.location}</span>
                          <span>Hosted by {circleEvent.host_name}</span>
                        </div>
                        <button className={`event-rsvp ${circleEvent.is_attending ? "is-attending" : ""}`} onClick={() => rsvpToEvent(circleEvent.id)} disabled={circleEvent.is_attending}>
                          {circleEvent.is_attending ? "You are attending" : "I’m interested"} <span aria-hidden="true">{circleEvent.is_attending ? "✓" : "→"}</span>
                        </button>
                      </div>
                    </article>
                  ))}
                </div>
              )}
              <p className="community-guidance">Meet in public places when meeting in person. Events are peer gatherings, not health appointments or medical advice.</p>
            </section>
          )}
        </section>
      )}

      {activeTab === "moderation" && (
        <section className="moderation-panel" aria-label="Community moderation">
          <div className="moderation-heading">
            <div>
              <p className="eyebrow">KEEP THE CIRCLE RESPECTFUL</p>
              <h3>Open content reports</h3>
              <p>Review reports and hide content that does not meet community guidelines.</p>
            </div>
            <span className="moderation-count">{moderationReports.length} open</span>
          </div>
          <p className="moderation-demo-note">
            Only the care desk can open this queue. Hiding a post removes it from the circle.
          </p>
          {moderationLoading ? (
            <div className="loading-state">Loading reports…</div>
          ) : moderationReports.length === 0 ? (
            <div className="empty-events">
              <h4>No open reports</h4>
              <p>Reports from posts and comments will appear here for review.</p>
            </div>
          ) : (
            <div className="moderation-list">
              {moderationReports.map((report) => (
                <article className="moderation-card" key={report.id}>
                  <div className="moderation-card-meta">
                    <span>{report.target_type === "post" ? "Post report" : "Comment report"}</span>
                    <span>{report.circle_name}</span>
                  </div>
                  <h4>{report.content_title}</h4>
                  <p className="moderation-content">{report.content_body}</p>
                  <div className="moderation-reason">
                    <strong>{reportReasons.find((reason) => reason.value === report.reason)?.label || "Other"}</strong>
                    <span>Reported by {report.reporter_name} · Posted by {report.content_author}</span>
                  </div>
                  {report.details && <p className="moderation-details">“{report.details}”</p>}
                  <div className="moderation-actions">
                    <button
                      className="button button-dark"
                      type="button"
                      disabled={moderationBusyId === report.id}
                      onClick={() => resolveReport(report.id, "hide")}
                    >
                      Hide content
                    </button>
                    <button
                      className="button button-outline"
                      type="button"
                      disabled={moderationBusyId === report.id}
                      onClick={() => resolveReport(report.id, "dismiss")}
                    >
                      Dismiss report
                    </button>
                  </div>
                </article>
              ))}
            </div>
          )}
        </section>
      )}

      {reportTarget && (
        <div className="report-dialog-backdrop">
          <section className="report-dialog" role="dialog" aria-modal="true" aria-labelledby="report-dialog-title">
            <div className="report-dialog-heading">
              <div>
                <p className="eyebrow">COMMUNITY GUIDELINES</p>
                <h2 id="report-dialog-title">Report this {reportTarget.type}</h2>
              </div>
              <button type="button" className="icon-close" onClick={closeReportDialog} aria-label="Close report form">×</button>
            </div>
            <p className="report-target-title">{reportTarget.title}</p>
            {error && <div className="inline-alert" role="alert">{error}</div>}
            <form onSubmit={submitReport}>
              <label>
                Why are you reporting this?
                <select value={reportReason} onChange={(event) => setReportReason(event.target.value)}>
                  {reportReasons.map((reason) => <option key={reason.value} value={reason.value}>{reason.label}</option>)}
                </select>
              </label>
              <label>
                Additional context <span className="optional">(optional)</span>
                <textarea
                  value={reportDetails}
                  onChange={(event) => setReportDetails(event.target.value)}
                  placeholder="Share a brief note to help the moderator review this."
                  maxLength={500}
                  rows="3"
                />
              </label>
              <div className="report-dialog-actions">
                <button className="button button-outline" type="button" onClick={closeReportDialog}>Cancel</button>
                <button className="button button-dark" type="submit" disabled={reportSubmitting}>
                  {reportSubmitting ? "Sending…" : "Submit report"}
                </button>
              </div>
            </form>
          </section>
        </div>
      )}
    </section>
  );
}
