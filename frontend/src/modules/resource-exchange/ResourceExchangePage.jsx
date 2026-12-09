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

function opensIn(item) {
  const hours = Number(item.preview_hours || 0);
  const minutes = Number(item.preview_minutes || 0);
  if (hours >= 1) return hours === 1 ? "Opens in 1 hour" : `Opens in ${hours} hours`;
  if (minutes >= 1) return minutes === 1 ? "Opens in 1 minute" : `Opens in ${minutes} minutes`;
  return "Opens in a few minutes";
}

const emptyListing = {
  title: "",
  category: "Baby clothes",
  condition: "Gently used",
  description: "",
  location: "",
  offer_type: "donate",
  price_kes: ""
};

function requestLabel(status) {
  return {
    pending: "Requested",
    accepted: "Accepted",
    rejected: "Declined",
    collecting: "Collection arranged",
    completed: "Completed",
    cancelled: "Cancelled",
    expired: "Expired"
  }[status] || status;
}

function formatDate(value) {
  return new Intl.DateTimeFormat("en", { month: "short", day: "numeric" }).format(new Date(value));
}

export default function ResourceExchangePage({ displayName, section = "browse", onSectionChange = () => {}, plan = "free", onUpgrade = () => {} }) {
  const [resources, setResources] = useState([]);
  const [myRequests, setMyRequests] = useState([]);
  const [category, setCategory] = useState("All items");
  const [listing, setListing] = useState(emptyListing);
  const [requestingId, setRequestingId] = useState(null);
  const [requestNote, setRequestNote] = useState("");
  const [arrangeId, setArrangeId] = useState(null);
  const [handoverNote, setHandoverNote] = useState("");
  const [delivery, setDelivery] = useState("meet");
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [success, setSuccess] = useState("");

  const loadResources = useCallback(async () => {
    try {
      setError("");
      const data = await api.getResources(category === "All items" ? "" : category, plan === "plus" ? "open" : "village");
      setResources(data);
    } catch (loadError) {
      setError(loadError.message);
    } finally {
      setLoading(false);
    }
  }, [category, plan]);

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

  async function submitListing(event) {
    event.preventDefault();
    if (!displayName) {
      setError("Add your name in your profile before offering an item.");
      return;
    }
    if (listing.offer_type === "sell") {
      const price = Number(listing.price_kes);
      if (!Number.isInteger(price) || price < 1 || price > 5000) {
        setError("Name a throwaway price, from KES 1 to 5,000.");
        return;
      }
    }
    try {
      setError("");
      await api.createResource({
        ...listing,
        owner_name: displayName,
        offer_type: listing.offer_type,
        price_kes: listing.offer_type === "sell" ? Number(listing.price_kes) : 0
      });
      setListing(emptyListing);
      await loadResources();
      onSectionChange("browse");
      setSuccess("Your item is listed. Thank you for passing it on.");
    } catch (submitError) {
      setError(submitError.message);
    }
  }

  async function submitRequest(event, resourceId) {
    event.preventDefault();
    if (!displayName) {
      setError("Add your name in your profile before requesting an item.");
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

  function saveLabel(item) {
    if (item.saved) return "Saved";
    return plan === "plus" ? "Save" : "Save with Plus";
  }

  async function toggleSave(item) {
    if (plan !== "plus") {
      setError("Saving an item for later is part of Mama Plus.");
      return;
    }
    try {
      setError("");
      await api.saveResource(item.id, !item.saved);
      await loadResources();
    } catch (saveError) {
      setError(saveError.message);
    }
  }

  async function updateStatus(requestId, status, note = "", nextDelivery = "meet") {
    try {
      setError("");
      await api.updateRequestStatus(requestId, displayName, status, note, nextDelivery);
      setArrangeId(null);
      setHandoverNote("");
      await Promise.all([loadResources(), loadRequests()]);
      const messages = {
        accepted: "You accepted the request. Next, agree a public place and time.",
        rejected: "You declined. The item can be requested again.",
        cancelled: "That request is closed.",
        collecting: nextDelivery === "bolt_send"
          ? "Bolt Send is noted. The recipient pays the ride. Confirm once the item arrives."
          : "The meeting is written down. The parent who asked confirms once they have the item.",
        completed: "Handover confirmed. This item has found a home."
      };
      setSuccess(messages[status] || "Updated.");
    } catch (updateError) {
      setError(updateError.message);
    }
  }

  useEffect(() => {
    if (!success) return undefined;
    const timer = window.setTimeout(() => setSuccess(""), 3500);
    return () => window.clearTimeout(timer);
  }, [success]);

  const intro = section === "requests"
    ? ["Your handovers.", "The person who listed the item accepts. Then you meet in public, or send it with Bolt Send. The recipient pays the ride."]
    : section === "offer"
      ? ["Pass it on.", "Give it, or name a throwaway price if you want it gone. The first handover stays in a public place."]
      : ["Something useful.", "Give an item, or sell it at a throwaway price. Nothing here is a shop."];

  return (
    <section className="share-page">
      <header className="page-intro share-page-intro">
        <div>
          <p className="kicker">Mama Share</p>
          <h1>{intro[0]}</h1>
          <p>{intro[1]}</p>
        </div>
        {section !== "offer" && (
          <div className="intro-action">
            <button className="button button-dark" type="button" onClick={() => onSectionChange("offer")}>
              Offer an item <span aria-hidden="true">+</span>
            </button>
          </div>
        )}
      </header>

      {error && (
        <div className="inline-alert" role="alert">
          <span>{error}</span>
          {error.includes("Mama Plus") && <button type="button" onClick={onUpgrade}>See Mama Plus</button>}
          <button onClick={() => setError("")} aria-label="Dismiss error">×</button>
        </div>
      )}
      {success && <div className="inline-success" role="status">{success}</div>}

      {section === "offer" && (
        <section className="listing-form-panel" id="listing-form" aria-labelledby="listing-form-title">
          <div className="form-panel-heading">
            <div><p className="kicker">Pass it on</p><h2 id="listing-form-title">Offer an item to another parent</h2></div>
            <button className="icon-close" type="button" onClick={() => onSectionChange("browse")} aria-label="Close form">×</button>
          </div>
          <form className="listing-form" onSubmit={submitListing}>
            <fieldset className="plan-choice">
              <legend>How it should go</legend>
              <label className={listing.offer_type === "donate" ? "is-on" : ""}>
                <input
                  type="radio"
                  name="offer_type"
                  checked={listing.offer_type === "donate"}
                  onChange={() => setListing({ ...listing, offer_type: "donate", price_kes: "" })}
                />
                <span>
                  <strong>Donate</strong>
                  <small>A gift. No price.</small>
                </span>
              </label>
              <label className={listing.offer_type === "sell" ? "is-on" : ""}>
                <input
                  type="radio"
                  name="offer_type"
                  checked={listing.offer_type === "sell"}
                  onChange={() => setListing({ ...listing, offer_type: "sell" })}
                />
                <span>
                  <strong>Sell</strong>
                  <small>A throwaway price, up to KES 5,000. Not a shop.</small>
                </span>
              </label>
            </fieldset>
            {listing.offer_type === "sell" && (
              <label>
                Throwaway price (KES)
                <input
                  type="number"
                  min="1"
                  max="5000"
                  step="1"
                  value={listing.price_kes}
                  onChange={(event) => setListing({ ...listing, price_kes: event.target.value })}
                  required
                />
              </label>
            )}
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
              <span>Meet in a public place, or use Bolt Send in the pilot. The recipient pays the ride. Malezi does not take the money.</span>
              <button className="button button-dark" type="submit">List this item <span aria-hidden="true">→</span></button>
            </div>
          </form>
        </section>
      )}

      {section === "browse" && <div className="share-content-layout">
        <div className="resource-catalog" id="resource-catalog">
          <div className="section-heading resource-heading">
            <div><p className="kicker">From one mother to another</p><h2>Available now</h2></div>
            <span className="catalog-count">{resources.length} items</span>
          </div>
          {resources.some((item) => item.preview_only) && (
            <p className="first-look-note">A few new items are in first look. Mama Plus sees them for 12 hours, then they open to the whole village.</p>
          )}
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
              <button className="text-button" type="button" onClick={() => onSectionChange("offer")}>Offer an item <span aria-hidden="true">→</span></button>
            </div>
          ) : (
            <div className="resource-grid">
              {resources.map((item) => (
                <article className={`resource-card ${item.preview_only ? "is-held" : ""}`} key={item.id}>
                  <div className="resource-card-content">
                    {item.preview_only ? (
                      <div className="preview-lock">
                        <span>First look · {item.category}</span>
                        <h3>{item.title}</h3>
                        <p className="preview-wait">{opensIn(item)}</p>
                        <p>Just offered by {item.owner_name}. Mama Plus can open it now.</p>
                        <button className="request-button" type="button" onClick={onUpgrade}>See it with Mama Plus</button>
                      </div>
                    ) : (
                    <>
                    <span className="resource-category-label">
                      {item.category} · {item.offer_type === "sell" ? `KES ${item.price_kes}` : "Gift"}
                    </span>
                    <h3>{item.title}</h3>
                    <div className="resource-chips">
                      <button className={`save-chip ${item.saved ? "is-saved" : ""}`} type="button" onClick={() => toggleSave(item)} aria-label={saveLabel(item)}>
                        {saveLabel(item)}
                      </button>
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
                          {item.offer_type === "sell" ? "Ask to buy" : "I would like this"} <span aria-hidden="true">→</span>
                        </button>
                      )
                    ) : (
                      <div className="resource-status">
                        <span className={`status-dot ${item.status}`} />
                        {item.status === "exchanged" ? "This item has found a home" : "Held for one request"}
                      </div>
                    )}
                    </>
                    )}
                  </div>
                </article>
              ))}
            </div>
          )}
        </div>

        <aside className="share-sidebar">
          <div className="share-values-card">
            <p className="kicker">How Mama Share works</p>
            <ol>
              <li><span>01</span><div><strong>Find or offer</strong><p>Browse useful essentials or list something in good condition.</p></div></li>
              <li><span>02</span><div><strong>Make a request</strong><p>Send a note to the mother offering the item.</p></div></li>
              <li><span>03</span><div><strong>Arrange together</strong><p>Meet in a public place, or send it with Bolt Send. The recipient pays that ride.</p></div></li>
            </ol>
            <div className="share-values-foot">Kindness travels both ways.</div>
          </div>

          <div className="safe-handover-card">
            <span className="safe-mark" aria-hidden="true">i</span>
            <div><strong>A note on safe handovers</strong><p>Keep your first meeting in a public place and bring someone you trust. Share only the contact details you are comfortable sharing.</p></div>
          </div>
        </aside>
      </div>}

      {section === "requests" && (
        <div className="requests-layout">
          <div className="my-requests-card" id="my-requests">
            <div className="my-requests-heading"><div><p className="kicker">Your handovers</p><h3>Requests</h3></div><span className="request-count">{myRequests.length}</span></div>
            {!displayName ? (
              <p className="requests-empty">Add your name in your profile to keep track of requests you make.</p>
            ) : myRequests.length === 0 ? (
              <p className="requests-empty">Your requests will appear here. When you find an item, send a note to its donor.</p>
            ) : (
              <div className="my-request-list">
                {myRequests.map((request) => (
                  <article className="my-request" key={request.id}>
                    <div>
                      <strong>{request.resource_title}</strong>
                      <span>
                        {request.offer_type === "sell" ? `KES ${request.price_kes}` : "Gift"}
                        {" · "}
                        {request.owner_name}
                      </span>
                    </div>
                    <span className={`request-status status-${request.status}`}>{requestLabel(request.status)}</span>
                    {request.handover_note ? <p className="requests-empty">{request.handover_note}</p> : null}
                    <div className="request-actions">
                      {request.viewer_role === "owner" && request.status === "pending" && (
                        <>
                          <button className="complete-button" type="button" onClick={() => updateStatus(request.id, "accepted")}>Accept</button>
                          <button className="text-button" type="button" onClick={() => updateStatus(request.id, "rejected")}>Decline</button>
                        </>
                      )}
                      {request.viewer_role === "requester" && request.status === "pending" && (
                        <button className="text-button" type="button" onClick={() => updateStatus(request.id, "cancelled")}>Cancel request</button>
                      )}
                      {request.status === "accepted" && arrangeId !== request.id && (
                        <button className="complete-button" type="button" onClick={() => { setArrangeId(request.id); setHandoverNote(""); setDelivery("meet"); }}>Arrange handover</button>
                      )}
                      {arrangeId === request.id && (
                        <form className="request-actions" onSubmit={(event) => {
                          event.preventDefault();
                          if (handoverNote.trim().length < 4) {
                            setError(delivery === "bolt_send"
                              ? "Name a public pickup point and the day. The recipient pays Bolt Send."
                              : "Say where and when you will meet.");
                            return;
                          }
                          updateStatus(request.id, "collecting", handoverNote.trim(), delivery);
                        }}>
                          <div className="category-filters" role="group" aria-label="How the item travels">
                            <button type="button" className={delivery === "meet" ? "filter-chip selected" : "filter-chip"} onClick={() => setDelivery("meet")}>Meet in public</button>
                            <button type="button" className={delivery === "bolt_send" ? "filter-chip selected" : "filter-chip"} onClick={() => setDelivery("bolt_send")}>Bolt Send</button>
                          </div>
                          {delivery === "bolt_send" && (
                            <p className="bolt-note">
                              Pilot rides with Bolt Send, at a discount for the village. The recipient pays the fare.
                              Malezi Kijiji does not book the trip or take the money. Still name a public pickup point.
                            </p>
                          )}
                          <input
                            value={handoverNote}
                            onChange={(event) => setHandoverNote(event.target.value)}
                            placeholder={delivery === "bolt_send" ? "Public pickup point, and the day" : "Saturday, noon, at the mall entrance"}
                            maxLength={200}
                            aria-label={delivery === "bolt_send" ? "Public pickup point and day" : "Where and when to meet"}
                          />
                          <button className="complete-button" type="submit">Save the plan</button>
                        </form>
                      )}
                      {request.delivery_method === "bolt_send" && request.status !== "accepted" && (
                        <p className="bolt-note">Bolt Send. The recipient pays the ride.</p>
                      )}
                      {request.viewer_role === "requester" && request.status === "collecting" && (
                        <button className="complete-button" type="button" onClick={() => updateStatus(request.id, "completed")}>Confirm handover</button>
                      )}
                      {request.viewer_role === "owner" && (request.status === "accepted" || request.status === "collecting") && (
                        <button className="text-button" type="button" onClick={() => updateStatus(request.id, "cancelled")}>Cancel handover</button>
                      )}
                    </div>
                  </article>
                ))}
              </div>
            )}
          </div>
          <div className="safe-handover-card">
            <span className="safe-mark" aria-hidden="true">i</span>
            <div><strong>A note on safe handovers</strong><p>Keep your first meeting in a public place and bring someone you trust. Share only the contact details you are comfortable sharing.</p></div>
          </div>
        </div>
      )}
    </section>
  );
}
