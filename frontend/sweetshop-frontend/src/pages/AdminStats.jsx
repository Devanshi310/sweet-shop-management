import { useEffect, useState } from "react";
import API from "../api/api";

export default function AdminStats() {
  const [stats, setStats] = useState(null);

  useEffect(() => {
    API.get("/admin/stats", {
      headers: {
        Authorization: `Bearer ${localStorage.getItem("token")}`,
      },
    })
      .then((res) => setStats(res.data))
      .catch(() => alert("Failed to load stats"));
  }, []);

  if (!stats) return <p>Loading stats...</p>;

  return (
    <div style={{ padding: "20px" }}>
      <h2>Admin Stats</h2>

      <p><b>Total Sweets:</b> {stats.total_sweets}</p>
      <p><b>Total Quantity:</b> {stats.total_quantity}</p>

      <h3>Low Stock Items</h3>
      {stats.low_stock_items.length === 0 ? (
        <p>No low stock items 🎉</p>
      ) : (
        <ul>
          {stats.low_stock_items.map((s) => (
            <li key={s.id}>
              {s.name} — Qty: {s.quantity}
            </li>
          ))}
        </ul>
      )}
    </div>
  );
}
