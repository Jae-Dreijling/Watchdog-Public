import { useEffect, useState } from "react";

function Events() {
  const [events, setEvents] = useState([]);

  useEffect(() => {
    fetch("http://127.0.0.1:5000/api/events")
      .then(res => res.json())
      .then(data => setEvents(data));
  }, []);

  return (
    <>
      <h2>Event History</h2>
      <table className="table table-hover">
        <thead>
          <tr>
            <th>Time</th>
            <th>Type</th>
            <th>Path</th>
            <th>Message</th>
          </tr>
        </thead>
        <tbody>
          {events.map((e, idx) => (
            <tr key={idx}>
              <td>{new Date(e.timestamp * 1000).toLocaleString()}</td>
              <td>{e.event_type}</td>
              <td>{e.path || "-"}</td>
              <td>{e.message || "-"}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </>
  );
}

export default Events;
