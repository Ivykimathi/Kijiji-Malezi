import { useLayoutEffect, useState } from "react";
import AuthPage from "./AuthPage.jsx";
import CirclesPage from "./modules/circles/CirclesPage.jsx";
import ResourceExchangePage from "./modules/resource-exchange/ResourceExchangePage.jsx";

const navigation = [
  {
    id: "circles",
    label: "Kijiji Circles",
    sections: [
      { id: "communities", label: "Communities", icon: "communities" },
      { id: "posts", label: "Posts", icon: "posts" },
      { id: "events", label: "Events", icon: "events" },
      { id: "moderation", label: "Moderation", icon: "moderation" }
    ]
  },
  {
    id: "share",
    label: "Mama Share",
    sections: [
      { id: "browse", label: "Browse items", icon: "browse" },
      { id: "requests", label: "My requests", icon: "requests" },
      { id: "offer", label: "Offer an item", icon: "offer" }
    ]
  }
];

const navigationIcons = {
  communities: (
    <>
      <circle cx="9" cy="8" r="3" />
      <circle cx="17" cy="9" r="2.25" />
      <path d="M3.5 19c.5-3 2.4-4.5 5.5-4.5s5 1.5 5.5 4.5M15 14.8c2.8-.2 4.6 1.2 5 3.7" />
    </>
  ),
  posts: (
    <>
      <path d="M8 6h12M8 12h12M8 18h8" />
      <circle cx="4" cy="6" r=".7" />
      <circle cx="4" cy="12" r=".7" />
      <circle cx="4" cy="18" r=".7" />
    </>
  ),
  events: (
    <>
      <rect x="3.5" y="5" width="17" height="15" rx="2" />
      <path d="M7.5 3v4M16.5 3v4M3.5 9h17" />
    </>
  ),
  moderation: (
    <>
      <path d="m12 3 7 3v5c0 4.6-2.8 7.8-7 10-4.2-2.2-7-5.4-7-10V6l7-3Z" />
      <path d="m9 11.5 2 2 4-4" />
    </>
  ),
  browse: (
    <>
      <circle cx="10.5" cy="10.5" r="6.5" />
      <path d="m15.5 15.5 4.5 4.5" />
    </>
  ),
  requests: (
    <>
      <path d="M8 6h12M8 12h12M8 18h12" />
      <circle cx="4" cy="6" r=".7" />
      <circle cx="4" cy="12" r=".7" />
      <circle cx="4" cy="18" r=".7" />
    </>
  ),
  offer: <path d="M12 5v14M5 12h14" />
};

function NavigationIcon({ name }) {
  return (
    <svg
      className="nav-icon"
      viewBox="0 0 24 24"
      fill="none"
      stroke="currentColor"
      strokeWidth="1.7"
      strokeLinecap="round"
      strokeLinejoin="round"
      aria-hidden="true"
      focusable="false"
    >
      {navigationIcons[name]}
    </svg>
  );
}

export default function App() {
  const [showCommunity, setShowCommunity] = useState(false);
  const [activePage, setActivePage] = useState("circles");
  const [activeCircleTab, setActiveCircleTab] = useState("posts");
  const [activeShareSection, setActiveShareSection] = useState("overview");
  const [displayName, setDisplayName] = useState(
    () => window.localStorage.getItem("malezi-display-name") || ""
  );
  const [nameDraft, setNameDraft] = useState(displayName);
  const [isEditingName, setIsEditingName] = useState(!displayName);
  const [notice, setNotice] = useState("");

  useLayoutEffect(() => {
    window.history.scrollRestoration = "manual";
    window.scrollTo(0, 0);
  }, []);

  function saveName(event) {
    event.preventDefault();
    const name = nameDraft.trim();
    if (!name) return;
    window.localStorage.setItem("malezi-display-name", name);
    setDisplayName(name);
    setIsEditingName(false);
    setNotice("Your display name is saved on this device.");
    window.setTimeout(() => setNotice(""), 3000);
  }

  function selectNavigationSection(pageId, sectionId) {
    setActivePage(pageId);
    if (pageId === "circles") setActiveCircleTab(sectionId);
    else setActiveShareSection(sectionId);
  }

  if (!showCommunity) {
    return <AuthPage onExplore={() => setShowCommunity(true)} />;
  }

  return (
    <div className="app-shell">
      <header className="app-header">
        <a className="brand" href="#" onClick={(event) => event.preventDefault()}>
          <span className="brand-mark" aria-hidden="true">M</span>
          <span className="brand-copy">
            <strong>Malezi Kijiji</strong>
            <small>A village of care</small>
          </span>
        </a>

        <div className="header-actions">
          <button className="back-to-welcome" type="button" onClick={() => setShowCommunity(false)}>
            Landing page
          </button>
          <form className="profile-form" onSubmit={saveName}>
            {isEditingName ? (
              <>
                <label className="sr-only" htmlFor="display-name">Your display name</label>
                <input
                  id="display-name"
                  value={nameDraft}
                  onChange={(event) => setNameDraft(event.target.value)}
                  placeholder="Your name"
                  maxLength={50}
                  required
                />
                <button className="profile-save" type="submit">Save name</button>
              </>
            ) : (
              <>
                <span className="profile-avatar" aria-hidden="true">{displayName.slice(0, 1).toUpperCase()}</span>
                <span className="profile-greeting">Hello, <strong>{displayName}</strong></span>
                <button
                  className="profile-edit"
                  type="button"
                  onClick={() => {
                    setNameDraft(displayName);
                    setIsEditingName(true);
                  }}
                >
                  Edit
                </button>
              </>
            )}
          </form>
        </div>
      </header>

      <div className="app-layout">
        <aside className="sidebar">
          <nav className="primary-nav" aria-label="Community sections">
            {navigation.map((item) => (
              <div className="nav-group" key={item.id}>
                <h2 className="nav-group-title">{item.label}</h2>
                <div className="nav-group-items">
                  {item.sections.map((section) => {
                    const selectedSection = item.id === "circles"
                      ? activeCircleTab
                      : activeShareSection === "overview" ? "browse" : activeShareSection;
                    const isActive = activePage === item.id && selectedSection === section.id;
                    return (
                      <button
                        key={section.id}
                        className={`nav-subitem ${isActive ? "is-active" : ""}`}
                        type="button"
                        aria-current={isActive ? "page" : undefined}
                        onClick={() => selectNavigationSection(item.id, section.id)}
                      >
                        <NavigationIcon name={section.icon} />
                        {section.label}
                      </button>
                    );
                  })}
                </div>
              </div>
            ))}
          </nav>

          <div className="privacy-card">
            <span className="privacy-mark" aria-hidden="true">i</span>
            <div>
              <strong>Peer support, not medical care</strong>
              <p>For health concerns, contact a qualified health worker.</p>
            </div>
          </div>
        </aside>

        <main className="main-area">
          <div className="page-content">
            {activePage === "circles" ? (
              <CirclesPage
                displayName={displayName}
                activeTab={activeCircleTab}
                onActiveTabChange={setActiveCircleTab}
              />
            ) : (
              <ResourceExchangePage displayName={displayName} activeSection={activeShareSection} />
            )}

            <footer className="site-footer">
              <span>Malezi Kijiji <span className="footer-dot">·</span> No mother navigates alone</span>
              <span>Take what helps. Leave what does not.</span>
            </footer>
          </div>
        </main>
      </div>
      {notice && <div className="toast" role="status">{notice}</div>}
    </div>
  );
}
