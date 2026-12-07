import { useCallback, useEffect, useState } from "react";
import { api } from "../../api.js";
import "./resource-exchange.css";

const categories = [
  "All items",
  "Baby clothes",
  "Diapers",
  "Blankets",
  "Baby care",
  "Maternity wear",
  "Feeding"
];

const emptyListing = {
  title: "",
  category: "Baby clothes",
  condition: "Gently used",
  description: "",
  location: ""
};

function formatDate(value) {
  return new Intl.DateTimeFormat("en", { month: "short", day: "numeric" }).format(new Date(value));
}

export default function ResourceExchangePage({ displayName, activeSection = "overview" }) {
  const [resources, setResources] = useState([]);
  const [myRequests, setMyRequests] = useState([]);
  const [category, setCategory] = useState("All items");
  const [listing, setListing] = useState(emptyListing);
  const [requestingId, setRequestingId] = useState(null);
  const [requestNote, setRequestNote] = useState("");
  const [showListingForm, setShowListingForm] = useState(false);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [success, setSuccess] = useState("");

  const loadResources = useCallback(async () => {
    try {
      setError("");
      const data = await api.getResources(category === "All items" ? "" : category);
      setResources(data);
    } catch (loadError) {
      setError(loadError.message);
    } finally {
      setLoading(false);
    }
  }, [category]);

  const loadRequests = useCallback(async () => {
    if (!displayName) {
      setMyRequests([]);
      return;
    }
    try {
      setMyRequests(await api.getRequests(displayName));
    } catch (loadError) {
      setError(loadError.message);
    }
  }, [displayName]);

  useEffect(() => { loadResources(); }, [loadResources]);
  useEffect(() => { loadRequests(); }, [loadRequests]);
  useEffect(() => {
    if (activeSection === "overview") return undefined;
    if (activeSection === "offer") setShowListingForm(true);

    const targetId = activeSection === "requests"
      ? "my-requests"
      : activeSection === "offer"
        ? "listing-form"
        : "resource-catalog";
    const frame = window.requestAnimationFrame(() => {
      document.getElementById(targetId)?.scrollIntoView({ behavior: "smooth", block: "start" });
    });
    return () => window.cancelAnimationFrame(frame);
  }, [activeSection]);

  async function submitListing(event) {
    event.preventDefault();
    if (!displayName) {
      setError("Add your display name in the top bar before offering an item.");
      return;
    }
    try {
      setError("");
      await api.createResource({ ...listing, owner_name: displayName });
      setListing(emptyListing);
      setShowListingForm(false);
      await loadResources();
      setSuccess("Your item is listed. Thank you for passing it on.");
    } catch (submitError) {
      setError(submitError.message);
    }
  }

  async function submitRequest(event, resourceId) {
    event.preventDefault();
    if (!displayName) {
      setError("Add your display name in the top bar before requesting an item.");
      return;
    }
    try {
      setError("");
      await api.requestResource(resourceId, {
        requester_name: displayName,
        note: requestNote.trim()
      });
      setRequestingId(null);
      setRequestNote("");
      await Promise.all([loadResources(), loadRequests()]);
      setSuccess("Your request has been sent to the donor.");
    } catch (requestError) {
      setError(requestError.message);
    }
  }

  async function updateStatus(requestId, status) {
    try {
      setError("");
      await api.updateRequestStatus(requestId, displayName, status);
      await Promise.all([loadResources(), loadRequests()]);
      setSuccess(status === "accepted"
        ? "You accepted the request. The requester can now arrange a handover."
        : "Exchange marked as complete. Thank you for supporting another mother.");
    } catch (updateError) {
      setError(updateError.message);
    }
  }

  useEffect(() => {
    if (!success) return undefined;
    const timer = window.setTimeout(() => setSuccess(""), 3500);
    return () => window.clearTimeout(timer);
  }, [success]);

  return (
    <section className="share-page">
      <header className="page-intro share-page-intro">
        <div>
          <p className="eyebrow">MAMA SHARE <span className="eyebrow-divider">/</span> RESOURCE EXCHANGE</p>
          <h1>Share what helps.</h1>
          <p>Offer useful items or request something from another mother in the community.</p>
        </div>
        <div className="intro-action">
          <button className="button button-dark" onClick={() => setShowListingForm((visible) => !visible)}>
            {showListingForm ? "Close form" : "Offer an item"} <span aria-hidden="true">{showListingForm ? "−" : "+"}</span>
          </button>
        </div>
      </header>

      {error && <div className="inline-alert" role="alert">{error}<button onClick={() => setError("")} aria-label="Dismiss error">×</button></div>}
      {success && <div className="inline-success" role="status">{success}</div>}

      {showListingForm && (
        <section className="listing-form-panel" id="listing-form" aria-labelledby="listing-form-title">
          <div className="form-panel-heading">
            <div><p className="eyebrow">PASS IT ON</p><h2 id="listing-form-title">Offer an item to another mother</h2></div>
            <button className="icon-close" onClick={() => setShowListingForm(false)} aria-label="Close form">×</button>
          </div>
          <form className="listing-form" onSubmit={submitListing}>
            <label>
              Item name
              <input
                value={listing.title}
                onChange={(event) => setListing({ ...listing, title: event.target.value })}
                placeholder="e.g. Cotton baby wraps"
                maxLength={90}
                required
              />
            </label>
            <div className="form-field-row">
              <label>
                Category
                <select value={listing.category} onChange={(event) => setListing({ ...listing, category: event.target.value })}>
                  {categories.slice(1).map((value) => <option key={value}>{value}</option>)}
                </select>
              </label>
              <label>
                Condition
                <select value={listing.condition} onChange={(event) => setListing({ ...listing, condition: event.target.value })}>
                  <option>New</option><option>Gently used</option><option>Well loved</option>
                </select>
              </label>
            </div>
            <label>
              A little more about it
              <textarea
                value={listing.description}
                onChange={(event) => setListing({ ...listing, description: event.target.value })}
                placeholder="Size, quantity, or anything a new owner should know"
                maxLength={500}
                rows="3"
                required
              />
            </label>
            <label>
              General area for handover
              <input
                value={listing.location}
                onChange={(event) => setListing({ ...listing, location: event.target.value })}
                placeholder="e.g. Westlands"
                maxLength={80}
                required
              />
            </label>
            <div className="form-panel-foot">
              <span>No payments. Please arrange a safe handover directly.</span>
              <button className="button button-dark" type="submit">List this item <span aria-hidden="true">→</span></button>
            </div>
          </form>
        </section>
      )}

      <div className="share-content-layout">
        <div className="resource-catalog" id="resource-catalog">
          <div className="section-heading resource-heading">
            <div><p className="eyebrow">FROM MOTHER TO MOTHER</p><h2>Find something useful</h2></div>
            <span className="catalog-count">{resources.length} items</span>
          </div>
          <div className="category-filters" role="group" aria-label="Filter by item category">
            {categories.map((item) => (
              <button
                className={category === item ? "filter-chip selected" : "filter-chip"}
                key={item}
                onClick={() => setCategory(item)}
                aria-pressed={category === item}
              >
                {item}
              </button>
            ))}
          </div>
          {loading ? (
            <div className="loading-state">Gathering available items…</div>
          ) : resources.length === 0 ? (
            <div className="empty-catalog">
              <span className="empty-catalog-mark" aria-hidden="true">M</span>
              <h3>Nothing listed in this category just yet</h3>
              <p>Check back soon, or offer something your family no longer needs.</p>
              <button className="text-button" onClick={() => setShowListingForm(true)}>Offer an item <span aria-hidden="true">→</span></button>
            </div>
          ) : (
            <div className="resource-grid">
              {resources.map((item, index) => (
                <article className={`resource-card resource-card-${index % 4 + 1}`} key={item.id}>
                  <div className="resource-card-content">
                    <span className="resource-category-label">{item.category}</span>
                    <div className="resource-card-title-row">
                      <h3>{item.title}</h3>
                      <span className="resource-condition">{item.condition}</span>
                    </div>
                    <p className="resource-description">{item.description}</p>
                    <div className="resource-meta">
                      <span><i className="meta-dot" /> {item.location}</span>
                      <span>Shared by {item.owner_name}</span>
                    </div>
                    {item.status === "available" ? (
                      requestingId === item.id ? (
                        <form className="request-form" onSubmit={(event) => submitRequest(event, item.id)}>
                          <label className="sr-only" htmlFor={`request-note-${item.id}`}>Optional note to the donor</label>
                          <textarea
                            id={`request-note-${item.id}`}
                            value={requestNote}
                            onChange={(event) => setRequestNote(event.target.value)}
                            placeholder="A short note to the donor (optional)"
                            maxLength={300}
                            rows="2"
                          />
                          <div><button type="button" className="text-button" onClick={() => setRequestingId(null)}>Cancel</button><button type="submit" className="button button-dark">Send request</button></div>
                        </form>
                      ) : (
                        <button className="request-button" onClick={() => setRequestingId(item.id)}>
                          I would like this <span aria-hidden="true">→</span>
                        </button>
                      )
                    ) : (
                      <div className="resource-status">
                        <span className={`status-dot ${item.status}`} />
                        {item.status === "requested" ? "A request is in progress" : "This item has found a home"}
                      </div>
                    )}
                  </div>
                </article>
              ))}
            </div>
          )}
        </div>

        <aside className="share-sidebar">
          <div className="share-values-card">
            <p className="eyebrow">HOW MAMA SHARE WORKS</p>
            <ol>
              <li><span>01</span><div><strong>Find or offer</strong><p>Browse useful essentials or list something in good condition.</p></div></li>
              <li><span>02</span><div><strong>Make a request</strong><p>Send a note to the mother offering the item.</p></div></li>
              <li><span>03</span><div><strong>Arrange together</strong><p>Agree on a safe, convenient handover directly.</p></div></li>
            </ol>
            <div className="share-values-foot">Kindness travels both ways.</div>
          </div>

          <div className="my-requests-card" id="my-requests">
            <div className="my-requests-heading"><div><p className="eyebrow">KEEP IN THE LOOP</p><h3>Your requests</h3></div><span className="request-count">{myRequests.length}</span></div>
            {!displayName ? (
              <p className="requests-empty">Add your name in the top bar to keep track of requests you make.</p>
            ) : myRequests.length === 0 ? (
              <p className="requests-empty">Your requests will appear here. When you find an item, send a note to its donor.</p>
            ) : (
              <div className="my-request-list">
                {myRequests.map((request) => (
                  <article className="my-request" key={request.id}>
                    <div><strong>{request.resource_title}</strong><span>Shared by {request.owner_name}</span></div>
                    <span className={`request-status status-${request.status}`}>{request.status}</span>
                    {request.viewer_role === "owner" && request.status === "pending" && (
                      <button className="complete-button" onClick={() => updateStatus(request.id, "accepted")}>Accept request</button>
                    )}
                    {request.viewer_role === "requester" && request.status === "accepted" && (
                      <button className="complete-button" onClick={() => updateStatus(request.id, "completed")}>Confirm exchange complete</button>
                    )}
                  </article>
                ))}
              </div>
            )}
          </div>

          <div className="safe-handover-card">
            <span className="safe-mark" aria-hidden="true">i</span>
            <div><strong>A note on safe handovers</strong><p>Keep your first meeting in a public place and bring someone you trust. Share only the contact details you are comfortable sharing.</p></div>
          </div>
        </aside>
      </div>
    </section>
  );
}
