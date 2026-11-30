import { BrowserRouter as Router, Routes, Route, Link } from "react-router-dom";
import Dashboard from "./pages/Dashboard";
import Applications from "./pages/Applications";
import Events from "./pages/Events";
import "bootstrap/dist/css/bootstrap.min.css";

function App() {
  return (
    <Router>
      <div className="d-flex flex-column min-vh-100">
        
        {/* Header */}
        <nav className="navbar navbar-expand navbar-dark bg-dark">
          <div className="container-fluid">
            <span className="navbar-brand">Watchdog</span>
            <div className="navbar-nav">
              <Link className="nav-link" to="/">Dashboard</Link>
              <Link className="nav-link" to="/applications">Monitored paths</Link>
              <Link className="nav-link" to="/events">Event History</Link>
            </div>
          </div>
        </nav>

        {/* Main content */}
        <main className="flex-fill container-fluid mt-4">
          <Routes>
            <Route path="/" element={<Dashboard />} />
            <Route path="/applications" element={<Applications />} />
            <Route path="/events" element={<Events />} />
          </Routes>
        </main>

        {/* Footer */}
        <footer className="bg-light text-center py-2 border-top">
          <small>Watchdog Application – Phase 4</small>
        </footer>

      </div>
    </Router>
  );
}


export default App;
