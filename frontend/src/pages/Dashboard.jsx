import { useEffect, useState } from "react";

function Dashboard() {
  const [overview, setOverview] = useState(null);

  useEffect(() => {
    fetch("http://127.0.0.1:5000/api/overview")
      .then(res => res.json())
      .then(data => setOverview(data));
  }, []);

  if (!overview) {
    return <p>Loading dashboard...</p>;
  }

  return (
    <>
      <h2>Dashboard Overview</h2>

      <div className="row mt-4">
        <div className="col-md">
          <div className="card text-center">
            <div className="card-body">
              <h5 className="card-title">Monitored Paths</h5>
              <p className="card-text fs-3">
                {overview.monitored_paths}
              </p>
            </div>
          </div>
        </div>

        <div className="col-md">
          <div className="card text-center text-danger">
            <div className="card-body">
              <h5 className="card-title">Error Events</h5>
              <p className="card-text fs-3">
                {overview.error_events}
              </p>
            </div>
          </div>
        </div>

        <div className="col-md">
          <div className="card text-center text-warning">
            <div className="card-body">
              <h5 className="card-title">Silence Events</h5>
              <p className="card-text fs-3">
                {overview.silence_events}
              </p>
            </div>
          </div>
        </div>

        <div className="col-md">
          <div className="card text-center text-info">
            <div className="card-body">
              <h5 className="card-title">Warning Events</h5>
              <p className="card-text fs-3">
                {overview.warning_events}
              </p>
            </div>
          </div>
        </div>

        <div className="col-md">
          <div className="card text-center">
            <div className="card-body">
              <h5 className="card-title">Total Events</h5>
              <p className="card-text fs-3">
                {overview.total_events}
              </p>
            </div>
          </div>
        </div>
      </div>

      <div className="mt-4">
        <strong>Last Event:</strong>{" "}
        {overview.last_event_time
          ? new Date(overview.last_event_time * 1000).toLocaleString()
          : "No events recorded"}
      </div>
    </>
  );
}

export default Dashboard;
