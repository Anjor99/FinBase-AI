
import "./Navbar.css";

function Navbar({ onToggleSidebar, isSidebarOpen }) {
  return (
    <header className="navbar">
      <div className="navbar-left">
        <button
          className="navbar-menu-button"
          onClick={onToggleSidebar}
          aria-label={isSidebarOpen ? "Close sidebar" : "Open sidebar"}
        >
          <span className="menu-icon">☰</span>
        </button>

        <div className="navbar-breadcrumb">
          <span className="navbar-breadcrumb-muted">Workspace</span>
          <span className="navbar-breadcrumb-divider">/</span>
          <span>New conversation</span>
        </div>
      </div>

      <div className="navbar-right">
        <div className="connection-status">
          <span className="status-dot" />
          <span>Ready</span>
        </div>

        <div className="navbar-avatar" title="FinBase AI">
          F
        </div>
      </div>
    </header>
  );
}

export default Navbar;
