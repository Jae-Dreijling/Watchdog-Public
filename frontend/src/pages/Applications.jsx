import { useEffect, useState } from "react";


function Applications() {
  const [apps, setApps] = useState([]);

  function fetchApplications() {
    fetch("http://127.0.0.1:5000/api/applications")
      .then(res => res.json())
      .then(data => setApps(data));
  }

  useEffect(() => {
    fetchApplications();

    const interval = setInterval(() => {
      fetchApplications();
    }, 30000); // 30 seconds

    return () => clearInterval(interval);
  }, []);

  const activeCount = apps.filter(a => a.monitoring_active).length;
  const errorCount = apps.filter(a => a.status === "ERROR").length;
  const silentCount = apps.filter(a => a.status === "SILENT").length;



  return (
    <>
    <div className="row mb-4">
      <div className="col">
        <div className="card text-bg-success">
          <div className="card-body">
            <h5 className="card-title">Active Windows</h5>
            <p className="card-text fs-4">{activeCount}</p>
          </div>
        </div>
      </div>

      <div className="col">
        <div className="card text-bg-danger">
          <div className="card-body">
            <h5 className="card-title">Errors</h5>
            <p className="card-text fs-4">{errorCount}</p>
          </div>
        </div>
      </div>

      <div className="col">
        <div className="card text-bg-warning">
          <div className="card-body">
            <h5 className="card-title">Silent</h5>
            <p className="card-text fs-4">{silentCount}</p>
          </div>
        </div>
      </div>
    </div>

    <button
      className="btn btn-primary mb-3"
      onClick={fetchApplications}
    >
      Refresh
    </button>

      <h2>Monitored paths</h2>
      <table className="table table-striped">
        <thead>
            <tr>
              <th>Path</th>
              <th>Last Activity</th>
              <th>Status</th>
              <th>Active Window</th>
              <th>Reset events</th>
            </tr>
        </thead>
        <small className="text-muted">
        Monitoring is active only during configured time windows.
        Silence detection is disabled outside active windows.
        </small>
        <tbody>
          {apps.map((app, idx) => (
            <tr key={idx}>
              <td>{app.path}</td>
              <td>{new Date(app.last_activity * 1000).toLocaleString()}</td>
              <td>
                <span className={`badge bg-${
                  app.status === "ERROR" ? "danger" :
                  app.status === "SILENT" ? "warning" :
                  app.status === "WARNING" ? "info" : "success"
                }`}>
                  {app.status}
                </span>
              </td>
              <td>
                <span className={`badge bg-${app.monitoring_active ? "success" : "secondary"}`}>
                  {app.monitoring_active ? "MONITORING" : "OUTSIDE WINDOW"}
                </span>
              </td>
              <td> 
                <button
                  className="btn btn-sm btn-outline-secondary"
                  onClick={() =>
                    fetch("http://127.0.0.1:5000/api/events/reset", {
                      method: "POST",
                      headers: { "Content-Type": "application/json" },
                      body: JSON.stringify({ path: app.path })
                    }).then(fetchApplications)
                  }
                >
                  Reset
                </button>
            </td>
            </tr>
          ))}
        </tbody>
      </table>
    </>
  );
}

export default Applications;
