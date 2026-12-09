import { useCallback, useEffect, useState } from "react";
import { api, getToken } from "./api.js";
import AuthPage from "./AuthPage.jsx";
import HomePage from "./HomePage.jsx";
import JournalPage from "./JournalPage.jsx";
import MamaWellPage from "./MamaWellPage.jsx";
import Mark from "./Mark.jsx";
import MembershipPage from "./MembershipPage.jsx";
import ResourcesPage from "./ResourcesPage.jsx";
import CirclesPage from "./modules/circles/CirclesPage.jsx";
import ResourceExchangePage from "./modules/resource-exchange/ResourceExchangePage.jsx";

const parentRoles = [
  ["mom", "Mother"],
  ["dad", "Father"]
];

const circleLinks = [
  ["communities", "Circles"],
  ["posts", "Conversation"],
  ["events", "Meetups"]
];

const shareLinks = [
  ["browse", "Browse"],
  ["requests", "Requests"],
  ["offer", "Offer an item"]
];

const wellLinks = [
  ["feel", "How I feel"],
  ["stories", "Stories"],
  ["ask", "Ask a host"],
  ["experts", "Clinicians"]
];

function Glyph({ name }) {
  const props = {
    width: 18,
    height: 18,
    viewBox: "0 0 24 24",
    fill: "none",
    stroke: "currentColor",
    strokeWidth: 1.8,
    strokeLinecap: "round",
    strokeLinejoin: "round",
    "aria-hidden": "true",
    focusable: "false"
  };
  if (name === "today") {
    return (
      <svg {...props}>
        <path d="M4 10.5 12 4l8 6.5" />
        <path d="M6 10v9.2a.8.8 0 0 0 .8.8H10v-5h4v5h3.2a.8.8 0 0 0 .8-.8V10" />
      </svg>
    );
  }
  if (name === "circles") {
    return (
      <svg {...props}>
        <circle cx="8" cy="9" r="2.2" />
        <circle cx="16" cy="9" r="2.2" />
        <path d="M4.5 17.5c.6-2 2.2-3 3.5-3s2.9 1 3.5 3" />
        <path d="M12.5 17.5c.6-2 2.2-3 3.5-3s2.9 1 3.5 3" />
      </svg>
    );
  }
  if (name === "share") {
    return (
      <svg {...props}>
        <path d="M12 20.5s-6.2-4-6.2-8.4A3.5 3.5 0 0 1 12 9.2a3.5 3.5 0 0 1 6.2 2.9c0 4.4-6.2 8.4-6.2 8.4z" />
      </svg>
    );
  }
  if (name === "resources") {
    return (
      <svg {...props}>
        <path d="M6 5.5h9.2A2.8 2.8 0 0 1 18 8.3V19H8.2A2.2 2.2 0 0 0 6 21.2V5.5z" />
        <path d="M6 19h12" />
        <path d="M9 9h6M9 12.5h6" />
      </svg>
    );
  }
  if (name === "well") {
    return (
      <svg {...props}>
        <circle cx="12" cy="12" r="8" />
        <path d="M12 8.5v4l2.2 1.4" />
      </svg>
    );
  }
  if (name === "journal") {
    return (
      <svg {...props}>
        <path d="M7 4.5h10.2A1.8 1.8 0 0 1 19 6.3V19H8.2A2.2 2.2 0 0 0 6 21.2V6.7A2.2 2.2 0 0 1 8.2 4.5" />
        <path d="M6 18h13" />
      </svg>
    );
  }
  if (name === "menu") {
    return (
      <svg {...props}>
        <path d="M4 7h16M4 12h16M4 17h16" />
      </svg>
    );
  }
  return (
    <svg {...props}>
      <path d="m12 3.6 1.7 5.1H19l-4.3 3.2 1.6 5.2L12 14.2 7.7 17.1 9.3 12 5 8.7h5.3z" />
    </svg>
  );
}

function Bell() {
  return (
    <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.8" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true" focusable="false">
      <path d="M6 9.2a6 6 0 0 1 12 0c0 4.2 1.4 5.6 1.4 5.6H4.6S6 13.4 6 9.2z" />
      <path d="M10 18.2a2 2 0 0 0 4 0" />
    </svg>
  );
}

function Chevron({ open }) {
  return (
    <svg className={`chevron ${open ? "is-open" : ""}`} width="16" height="16" viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" strokeWidth="1.8" strokeLinecap="round" strokeLinejoin="round">
      <path d="m6 9 6 6 6-6" />
    </svg>
  );
}

export default function App() {
  const [user, setUser] = useState(null);
  const [ready, setReady] = useState(false);
  const [page, setPage] = useState("today");
  const [circleTab, setCircleTab] = useState("communities");
  const [shareTab, setShareTab] = useState("browse");
  const [wellTab, setWellTab] = useState("feel");
  const [circlesOpen, setCirclesOpen] = useState(true);
  const [shareOpen, setShareOpen] = useState(true);
  const [wellOpen, setWellOpen] = useState(true);
  const [navOpen, setNavOpen] = useState(false);
  const [profileOpen, setProfileOpen] = useState(false);
  const [profileError, setProfileError] = useState("");
  const [profileChild, setProfileChild] = useState("expecting");
  const [focusCircleId, setFocusCircleId] = useState("");
  const [notices, setNotices] = useState([]);
  const [noticesOpen, setNoticesOpen] = useState(false);
  const clearCircleFocus = useCallback(() => setFocusCircleId(""), []);

  useEffect(() => {
    if (!getToken()) {
      setReady(true);
      return;
    }
    api.me().then(setUser).catch(() => setUser(null)).finally(() => setReady(true));
  }, []);

  const loadNotices = useCallback(() => {
    if (!getToken()) return;
    api.notices().then(setNotices).catch(() => {});
  }, []);

  useEffect(() => {
    if (!user) {
      setNotices([]);
      return;
    }
    loadNotices();
  }, [user, page, loadNotices]);

  useEffect(() => {
    if (profileOpen && user) setProfileChild(user.child_status === "born" ? "born" : "expecting");
  }, [profileOpen, user]);

  function openPage(nextPage, tab, circleId) {
    setPage(nextPage);
    if (nextPage === "circles") {
      setCirclesOpen(true);
      if (tab) setCircleTab(tab);
      if (circleId) setFocusCircleId(circleId);
    }
    if (nextPage === "share") {
      setShareOpen(true);
      setShareTab(tab || "browse");
    }
    if (nextPage === "well") {
      setWellOpen(true);
      setWellTab(tab || "feel");
    }
    setNavOpen(false);
    window.scrollTo(0, 0);
  }

  async function openNotice(notice) {
    setNoticesOpen(false);
    setNavOpen(false);
    if (!notice.read_at) {
      try {
        const updated = await api.readNotice(notice.id);
        setNotices((current) => current.map((item) => item.id === notice.id ? updated : item));
      } catch {
        /* The room still opens if the notice cannot be marked. */
      }
    }
    openPage(notice.target_page, notice.target_tab || undefined, notice.target_id || undefined);
  }

  async function saveProfile(event) {
    event.preventDefault();
    const form = new FormData(event.currentTarget);
    try {
      setProfileError("");
      const payload = {
        name: String(form.get("name") || ""),
        stage_note: String(form.get("stage_note") || "")
      };
      if (!user.is_moderator) {
        payload.parent_role = String(form.get("parent_role") || "mom");
        payload.child_status = String(form.get("child_status") || "expecting");
        payload.due_on = payload.child_status === "expecting" ? String(form.get("due_on") || "") : "";
        payload.child_born_on = payload.child_status === "born" ? String(form.get("child_born_on") || "") : "";
      }
      const updated = await api.updateProfile(payload);
      setUser(updated);
      setProfileOpen(false);
    } catch (error) {
      setProfileError(error.message);
    }
  }

  async function signOut() {
    await api.logout();
    setUser(null);
    setPage("today");
    setNavOpen(false);
    setProfileOpen(false);
  }

  if (!ready) {
    return <main className="boot"><Mark /><p>Opening the village…</p></main>;
  }

  if (!user) {
    return (
      <AuthPage onSignedIn={(nextUser, meta) => {
        setUser(nextUser);
        if (meta?.fresh && nextUser.child_status !== "born") setPage("resources");
      }} />
    );
  }

  const circleItems = user.is_moderator ? [...circleLinks, ["moderation", "Care desk"]] : circleLinks;
  const unreadCount = notices.filter((notice) => !notice.read_at).length;
  const roomChips = page === "circles" ? circleItems : page === "share" ? shareLinks : page === "well" ? wellLinks : null;
  const roomTab = page === "circles" ? circleTab : page === "share" ? shareTab : wellTab;
  const dock = [
    ["today", "Today", "Today"],
    ["resources", "Resources", "Resources"],
    ["circles", "Circles", "Kijiji Circles"],
    ["share", "Share", "Mama Share"],
    ["well", "Well", "MamaWell"],
    ["plus", "Plus", "Mama Plus"]
  ];

  return (
    <div className="app-shell">
      <button
        className={`sidebar-backdrop ${navOpen ? "is-open" : ""}`}
        type="button"
        aria-label="Close menu"
        tabIndex={navOpen ? 0 : -1}
        onClick={() => setNavOpen(false)}
      />
      <aside className={`sidebar ${navOpen ? "is-open" : ""}`} aria-label="Village">
        <div className="sidebar-brand-row">
          <button className="brand brand-button" type="button" onClick={() => openPage("today")}>
            <Mark size={40} />
            <span className="brand-copy">
              <strong>Malezi Kijiji</strong>
              <small>Village desk</small>
            </span>
          </button>
          <button className="notice-bell" type="button" aria-label={unreadCount ? `${unreadCount} new notices` : "Notices"} onClick={() => setNoticesOpen(true)}>
            <Bell />
            {unreadCount > 0 && <span className="count-pip">{unreadCount}</span>}
          </button>
          <button className="sidebar-close" type="button" aria-label="Close menu" onClick={() => setNavOpen(false)}>×</button>
        </div>

        <nav className="side-nav">
          <button className={`nav-link ${page === "today" ? "is-active" : ""}`} type="button" aria-current={page === "today" ? "page" : undefined} onClick={() => openPage("today")}>
            <Glyph name="today" />
            <span>Today</span>
            {unreadCount > 0 && <span className="count-pip">{unreadCount}</span>}
          </button>
          <button className={`nav-link ${page === "resources" ? "is-active" : ""}`} type="button" aria-current={page === "resources" ? "page" : undefined} onClick={() => openPage("resources")}>
            <Glyph name="resources" />
            <span>Resources</span>
          </button>

          <div className={`nav-group ${page === "circles" ? "is-current" : ""}`}>
            <div className="nav-parent">
              <button className="nav-parent-main" type="button" onClick={() => openPage("circles", circleTab)}>
                <Glyph name="circles" />
                <span>Kijiji Circles</span>
              </button>
              <button className="nav-chevron" type="button" aria-expanded={circlesOpen} aria-label={circlesOpen ? "Collapse Kijiji Circles" : "Expand Kijiji Circles"} onClick={() => setCirclesOpen((open) => !open)}>
                <Chevron open={circlesOpen} />
              </button>
            </div>
            {circlesOpen && (
              <div className="nav-sub" role="group" aria-label="Kijiji Circles">
                {circleItems.map(([id, label]) => (
                  <button
                    key={id}
                    type="button"
                    className={page === "circles" && circleTab === id ? "is-active" : ""}
                    aria-current={page === "circles" && circleTab === id ? "page" : undefined}
                    onClick={() => openPage("circles", id)}
                  >
                    {label}
                  </button>
                ))}
              </div>
            )}
          </div>

          <div className={`nav-group ${page === "share" ? "is-current" : ""}`}>
            <div className="nav-parent">
              <button className="nav-parent-main" type="button" onClick={() => openPage("share", shareTab)}>
                <Glyph name="share" />
                <span>Mama Share</span>
              </button>
              <button className="nav-chevron" type="button" aria-expanded={shareOpen} aria-label={shareOpen ? "Collapse Mama Share" : "Expand Mama Share"} onClick={() => setShareOpen((open) => !open)}>
                <Chevron open={shareOpen} />
              </button>
            </div>
            {shareOpen && (
              <div className="nav-sub" role="group" aria-label="Mama Share">
                {shareLinks.map(([id, label]) => (
                  <button
                    key={id}
                    type="button"
                    className={page === "share" && shareTab === id ? "is-active" : ""}
                    aria-current={page === "share" && shareTab === id ? "page" : undefined}
                    onClick={() => openPage("share", id)}
                  >
                    {label}
                  </button>
                ))}
              </div>
            )}
          </div>

          <div className={`nav-group ${page === "well" ? "is-current" : ""}`}>
            <div className="nav-parent">
              <button className="nav-parent-main" type="button" onClick={() => openPage("well", wellTab)}>
                <Glyph name="well" />
                <span>MamaWell</span>
              </button>
              <button className="nav-chevron" type="button" aria-expanded={wellOpen} aria-label={wellOpen ? "Collapse MamaWell" : "Expand MamaWell"} onClick={() => setWellOpen((open) => !open)}>
                <Chevron open={wellOpen} />
              </button>
            </div>
            {wellOpen && (
              <div className="nav-sub" role="group" aria-label="MamaWell">
                {wellLinks.map(([id, label]) => (
                  <button
                    key={id}
                    type="button"
                    className={page === "well" && wellTab === id ? "is-active" : ""}
                    aria-current={page === "well" && wellTab === id ? "page" : undefined}
                    onClick={() => openPage("well", id)}
                  >
                    {label}
                  </button>
                ))}
              </div>
            )}
          </div>

          <button className={`nav-link ${page === "journal" ? "is-active" : ""}`} type="button" aria-current={page === "journal" ? "page" : undefined} onClick={() => openPage("journal")}>
            <Glyph name="journal" />
            <span>Journal</span>
          </button>
          <button className={`nav-link ${page === "plus" ? "is-active" : ""}`} type="button" aria-current={page === "plus" ? "page" : undefined} onClick={() => openPage("plus")}>
            <Glyph name="plus" />
            <span>Mama Plus</span>
          </button>
        </nav>

        <button className="sidebar-user" type="button" onClick={() => { setProfileOpen(true); setNavOpen(false); }}>
          <span className="avatar">{user.name.slice(0, 1).toUpperCase()}</span>
          <span className="sidebar-user-copy">
            <strong>{user.name}</strong>
            <small>{user.plan === "plus" ? "Mama Plus" : "Village"}</small>
          </span>
        </button>
      </aside>

      <div className="workspace">
        <header className="mobile-bar">
          <div className="mobile-bar-row">
            <button className="menu-button" type="button" aria-label="Open menu" aria-expanded={navOpen} onClick={() => setNavOpen(true)}>
              <Glyph name="menu" />
            </button>
            <strong>Malezi Kijiji</strong>
            <span className="mobile-bar-actions">
              <button className="notice-bell" type="button" aria-label={unreadCount ? `${unreadCount} new notices` : "Notices"} onClick={() => setNoticesOpen(true)}>
                <Bell />
                {unreadCount > 0 && <span className="count-pip">{unreadCount}</span>}
              </button>
              <button className="avatar-button" type="button" onClick={() => setProfileOpen(true)} aria-label="Your profile">
                {user.name.slice(0, 1).toUpperCase()}
              </button>
            </span>
          </div>
          {roomChips && (
            <div className="room-bar" role="tablist" aria-label="Rooms">
              {roomChips.map(([id, label]) => (
                <button
                  key={id}
                  type="button"
                  role="tab"
                  aria-selected={roomTab === id}
                  className={roomTab === id ? "is-active" : ""}
                  onClick={() => openPage(page, id)}
                >
                  {label}
                </button>
              ))}
            </div>
          )}
        </header>

        <main className="page-content">
          {page === "today" && (
            <HomePage
              user={user}
              onOpen={openPage}
              onUpgrade={() => openPage("plus")}
              notices={notices}
              onOpenNotice={openNotice}
            />
          )}
          {page === "circles" && (
            <CirclesPage
              displayName={user.name}
              activeTab={circleTab}
              onActiveTabChange={setCircleTab}
              plan={user.plan}
              isModerator={user.is_moderator}
              onUpgrade={() => openPage("plus")}
              focusCircleId={focusCircleId}
              onFocusApplied={clearCircleFocus}
            />
          )}
          {page === "share" && (
            <ResourceExchangePage
              displayName={user.name}
              section={shareTab}
              onSectionChange={(next) => openPage("share", next)}
              plan={user.plan}
              onUpgrade={() => openPage("plus")}
            />
          )}
          {page === "resources" && (
            <ResourcesPage user={user} onOpenCheckin={() => openPage("well", "feel")} />
          )}
          {page === "well" && (
            <MamaWellPage
              user={user}
              section={wellTab}
              onUpgrade={() => openPage("plus")}
              onUser={setUser}
              onOpenResources={() => openPage("resources")}
            />
          )}
          {page === "journal" && <JournalPage user={user} onUpgrade={() => openPage("plus")} />}
          {page === "plus" && <MembershipPage user={user} onUser={setUser} />}
          <footer className="site-footer">
            <span>Malezi Kijiji · No mother has to do the day alone</span>
            <span>Peer company, not medical care</span>
          </footer>
        </main>
      </div>

      <nav className="dock" aria-label="Village rooms">
        {dock.map(([id, label, full]) => (
          <button
            key={id}
            type="button"
            className={page === id ? "is-active" : ""}
            aria-current={page === id ? "page" : undefined}
            aria-label={full}
            onClick={() => openPage(id, id === "circles" ? circleTab : id === "share" ? shareTab : id === "well" ? wellTab : undefined)}
          >
            <span className="dock-icon">
              <Glyph name={id === "well" ? "well" : id} />
              {id === "today" && unreadCount > 0 && <i className="dock-pip">{unreadCount}</i>}
            </span>
            <span>{label}</span>
          </button>
        ))}
      </nav>

      {noticesOpen && (
        <div className="sheet-backdrop" onClick={() => setNoticesOpen(false)}>
          <section className="sheet notice-sheet" aria-label="For you" onClick={(event) => event.stopPropagation()}>
            <div className="sheet-heading">
              <div>
                <p className="kicker">For you</p>
                <h2>{unreadCount ? `${unreadCount} new` : "You are up to date"}</h2>
              </div>
              <button className="icon-close" type="button" onClick={() => setNoticesOpen(false)} aria-label="Close">×</button>
            </div>
            {notices.length === 0 ? (
              <p className="quiet">An offered item, a gathering, a new circle, a host reply, a clinician reply, or a Mama Share request will show up here. Circle posts stay in the conversation.</p>
            ) : (
              <ul className="notice-list">
                {notices.map((notice) => (
                  <li key={notice.id}>
                    <button type="button" className={notice.read_at ? "is-read" : ""} onClick={() => openNotice(notice)}>
                      <strong>{notice.title}</strong>
                      <span>{notice.body}</span>
                    </button>
                  </li>
                ))}
              </ul>
            )}
          </section>
        </div>
      )}

      {profileOpen && (
        <div className="sheet-backdrop" onClick={() => setProfileOpen(false)}>
          <form className="sheet" onClick={(event) => event.stopPropagation()} onSubmit={saveProfile}>
            <div className="sheet-heading">
              <div>
                <p className="kicker">Your place</p>
                <h2>{user.name}</h2>
              </div>
              <button className="icon-close" type="button" onClick={() => setProfileOpen(false)} aria-label="Close">×</button>
            </div>
            <label>
              Name other parents see
              <input name="name" defaultValue={user.name} maxLength={50} required />
            </label>
            {!user.is_moderator && (
              <>
                <label>
                  You are
                  <select name="parent_role" defaultValue={user.parent_role === "dad" ? "dad" : "mom"}>
                    {parentRoles.map(([id, label]) => <option key={id} value={id}>{label}</option>)}
                  </select>
                </label>
                <label>
                  The baby
                  <select name="child_status" value={profileChild} onChange={(event) => setProfileChild(event.target.value)}>
                    <option value="expecting">Still on the way</option>
                    <option value="born">Already born</option>
                  </select>
                </label>
                {profileChild === "born" ? (
                  <label>
                    Child's birth date
                    <input name="child_born_on" type="date" defaultValue={user.child_born_on || ""} max={new Date().toISOString().slice(0, 10)} required />
                  </label>
                ) : (
                  <label>
                    Due date <span className="optional">optional</span>
                    <input name="due_on" type="date" defaultValue={user.due_on || ""} />
                  </label>
                )}
              </>
            )}
            <label>
              A short note
              <input name="stage_note" defaultValue={user.stage_note} maxLength={80} placeholder="First baby" />
            </label>
            {!user.is_moderator && <p className="source-line">Where you are: {user.stage}. A birth date sets this.</p>}
            {profileError && <p className="form-notice">{profileError}</p>}
            <div className="sheet-actions">
              <button className="text-link" type="button" onClick={signOut}>Sign out</button>
              <button className="button button-dark" type="submit">Save</button>
            </div>
          </form>
        </div>
      )}
    </div>
  );
}
